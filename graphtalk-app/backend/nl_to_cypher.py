"""NL to Cypher Pipeline - Converts Korean natural language to Cypher.

Uses OpenAI LLM with ontology contract context for accurate query generation.
"""
import json
import re
from dataclasses import dataclass
from typing import Optional
from openai import OpenAI
from config import get_settings
from schema_explorer import get_schema_explorer
from query_guard import get_query_guard


@dataclass
class CypherGenerationResult:
    """Result of NL to Cypher conversion."""
    success: bool
    cypher: str = ""
    params: dict = None
    interpretation_ko: str = ""
    explanation_ko: list[str] = None
    result_shape: str = "table"  # "table" or "graph"
    error_ko: Optional[str] = None

    def __post_init__(self):
        if self.params is None:
            self.params = {}
        if self.explanation_ko is None:
            self.explanation_ko = []


class NLToCypherPipeline:
    """Pipeline for converting Korean natural language to Cypher queries."""

    SYSTEM_PROMPT = """당신은 Neo4j Cypher 쿼리 전문가입니다.
사용자의 한국어 질문을 Neo4j Cypher 쿼리로 변환합니다.

중요한 규칙:
1. 반드시 읽기 전용 쿼리만 생성하세요 (CREATE, MERGE, DELETE, SET, REMOVE 사용 금지)
2. 항상 LIMIT을 포함하세요 (기본값: 50)
3. CALL, APOC, db., system. 등의 시스템 함수 사용 금지
4. 제공된 스키마의 라벨과 관계 타입만 사용하세요
5. 결과는 반드시 JSON 형식으로 반환하세요
6. **그래프 시각화 쿼리 필수 규칙**: "그래프", "관계", "연결" 등의 키워드가 있으면:
   - 반드시 관계 변수를 RETURN에 포함하세요 (예: RETURN e, r, s - 노드와 관계 모두)
   - 절대로 관계를 생략하지 마세요 (잘못: RETURN e, s / 올바름: RETURN e, r, s)
   - result_shape는 "graph"로 설정하세요

{schema_context}

응답 형식 (반드시 이 JSON 형식을 따르세요):
{{
  "interpretation_ko": "사용자 질문에 대한 해석 (한국어)",
  "cypher": "생성된 Cypher 쿼리",
  "params": {{}},
  "result_shape": "table 또는 graph",
  "explanation_ko": ["쿼리 설명 1", "쿼리 설명 2"]
}}

result_shape 선택 기준:
- "table": 속성 조회, 목록 조회, 집계 쿼리
- "graph": 관계 탐색, 경로 조회, 연결된 노드 조회 (반드시 관계 변수를 RETURN에 포함!)
"""

    def __init__(self):
        """Initialize the pipeline."""
        settings = get_settings()
        self.client = OpenAI(api_key=settings.openai_api_key)
        self.model = settings.openai_model
        self.schema_explorer = get_schema_explorer()
        self.guard = get_query_guard(
            settings.contract_path,
            settings.default_limit,
            settings.max_limit,
            settings.max_depth
        )

    def generate(self, question: str, top_k: int = 50) -> CypherGenerationResult:
        """Generate Cypher query from Korean question."""
        try:
            # Check for exact match in examples first (for graph visualization queries)
            if any(keyword in question for keyword in ["그래프", "관계", "연결"]):
                exact_match = self._find_exact_example(question)
                if exact_match:
                    return CypherGenerationResult(
                        success=True,
                        cypher=exact_match["cypher"].replace("LIMIT 100", f"LIMIT {top_k}").replace("LIMIT 50", f"LIMIT {top_k}"),
                        interpretation_ko=f"'{question}'에 대한 쿼리를 생성했습니다.",
                        explanation_ko=["예시 쿼리를 기반으로 생성됨"],
                        result_shape="graph"
                    )

            # Get schema context for prompt
            schema_context = self.schema_explorer.get_prompt_context()
            system_prompt = self.SYSTEM_PROMPT.format(schema_context=schema_context)

            # Call LLM
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"질문: {question}\n\nLIMIT은 {top_k}로 설정하세요."}
                ],
                temperature=0.1,
                response_format={"type": "json_object"}
            )

            # Parse response
            content = response.choices[0].message.content
            result = self._parse_llm_response(content)

            if not result.success:
                return result

            # Post-process: ensure relationships are included for graph queries
            if any(keyword in question for keyword in ["그래프", "관계", "연결"]):
                result.cypher = self._ensure_relationship_in_return(result.cypher)
                result.result_shape = "graph"

            # Validate with query guard
            guard_result = self.guard.validate(result.cypher)
            if not guard_result.valid:
                # Try to repair the query
                repaired = self._repair_query(question, result.cypher, guard_result.error_ko, top_k)
                if repaired.success:
                    return repaired
                return CypherGenerationResult(
                    success=False,
                    cypher=result.cypher,
                    error_ko=guard_result.error_ko
                )

            # Update cypher with potentially modified query (e.g., added LIMIT)
            result.cypher = guard_result.query
            return result

        except Exception as e:
            return CypherGenerationResult(
                success=False,
                error_ko=f"쿼리 생성 중 오류 발생: {str(e)}"
            )

    def _parse_llm_response(self, content: str) -> CypherGenerationResult:
        """Parse LLM JSON response."""
        try:
            data = json.loads(content)
            return CypherGenerationResult(
                success=True,
                cypher=data.get("cypher", ""),
                params=data.get("params", {}),
                interpretation_ko=data.get("interpretation_ko", ""),
                explanation_ko=data.get("explanation_ko", []),
                result_shape=data.get("result_shape", "table")
            )
        except json.JSONDecodeError as e:
            # Try to extract Cypher from non-JSON response
            cypher_match = re.search(r'```cypher\n(.*?)\n```', content, re.DOTALL)
            if cypher_match:
                return CypherGenerationResult(
                    success=True,
                    cypher=cypher_match.group(1).strip(),
                    interpretation_ko="쿼리가 생성되었습니다.",
                    result_shape="table"
                )
            return CypherGenerationResult(
                success=False,
                error_ko=f"LLM 응답 파싱 오류: {str(e)}"
            )

    def _repair_query(self, question: str, original_cypher: str, error: str, top_k: int) -> CypherGenerationResult:
        """Attempt to repair a failed query."""
        try:
            repair_prompt = f"""이전에 생성한 쿼리에 오류가 있습니다. 수정해주세요.

원래 질문: {question}
생성된 쿼리: {original_cypher}
오류: {error}

수정된 쿼리를 JSON 형식으로 반환하세요.
"""
            schema_context = self.schema_explorer.get_prompt_context()
            system_prompt = self.SYSTEM_PROMPT.format(schema_context=schema_context)

            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": repair_prompt}
                ],
                temperature=0.1,
                response_format={"type": "json_object"}
            )

            content = response.choices[0].message.content
            result = self._parse_llm_response(content)

            if result.success:
                # Validate repaired query
                guard_result = self.guard.validate(result.cypher)
                if guard_result.valid:
                    result.cypher = guard_result.query
                    return result

            return CypherGenerationResult(
                success=False,
                error_ko="쿼리 수정에 실패했습니다."
            )

        except Exception as e:
            return CypherGenerationResult(
                success=False,
                error_ko=f"쿼리 수정 중 오류: {str(e)}"
            )

    def _find_exact_example(self, question: str) -> Optional[dict]:
        """Find an exact or close match in examples."""
        examples = self.schema_explorer.get_examples()
        question_lower = question.lower().strip()

        # First try exact match
        for example in examples:
            if example.get("question_ko", "").lower().strip() == question_lower:
                return example

        # Then try partial match for graph visualization queries
        for example in examples:
            example_q = example.get("question_ko", "").lower()
            # Check if key terms match
            if "그래프" in question_lower and "그래프" in example_q:
                # Extract main subject (e.g., "직원과 스킬", "스킬 계층")
                if any(term in question_lower and term in example_q
                       for term in ["직원", "스킬", "프로젝트", "도메인", "조직", "부서"]):
                    return example

        return None

    def _ensure_relationship_in_return(self, cypher: str) -> str:
        """Ensure relationships are included in RETURN clause for graph queries."""
        # Pattern: MATCH (a)-[r:TYPE]->(b) ... RETURN a, b
        # Should become: RETURN a, r, b

        import re

        # Find relationship variables in MATCH clause
        rel_pattern = r'\[(\w+):\w+\]'
        rel_vars = re.findall(rel_pattern, cypher)

        if not rel_vars:
            return cypher

        # Check if RETURN clause is missing relationship variables
        return_match = re.search(r'RETURN\s+(.+?)(?:\s+LIMIT|\s+ORDER|\s*$)', cypher, re.IGNORECASE)
        if not return_match:
            return cypher

        return_clause = return_match.group(1)

        # Check if any relationship variable is missing from RETURN
        missing_rels = [r for r in rel_vars if r not in return_clause]

        if missing_rels:
            # Add missing relationships to RETURN clause
            # Find position after first variable in RETURN
            parts = return_clause.split(',')
            if len(parts) >= 1:
                # Insert relationship after first node
                new_return = parts[0].strip()
                for rel in missing_rels:
                    new_return += f", {rel}"
                for part in parts[1:]:
                    new_return += f", {part.strip()}"

                cypher = re.sub(
                    r'RETURN\s+.+?(?=\s+LIMIT|\s+ORDER|\s*$)',
                    f'RETURN {new_return}',
                    cypher,
                    flags=re.IGNORECASE
                )

        return cypher


# Singleton instance
_pipeline_instance: Optional[NLToCypherPipeline] = None


def get_nl_to_cypher_pipeline() -> NLToCypherPipeline:
    """Get or create singleton NLToCypherPipeline instance."""
    global _pipeline_instance
    if _pipeline_instance is None:
        _pipeline_instance = NLToCypherPipeline()
    return _pipeline_instance

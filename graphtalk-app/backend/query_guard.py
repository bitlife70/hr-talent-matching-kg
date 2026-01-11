"""Query Guard - Validates Cypher queries for safety.

Ensures read-only execution and prevents dangerous operations.
"""
import re
import json
from dataclasses import dataclass
from typing import Optional
from pathlib import Path


@dataclass
class GuardResult:
    """Result of query validation."""
    valid: bool
    query: str  # Possibly modified query (with LIMIT added)
    error_ko: Optional[str] = None
    error_details: Optional[list[str]] = None


class QueryGuard:
    """Validates and sanitizes Cypher queries."""

    # Disallowed write operations
    WRITE_KEYWORDS = [
        "CREATE", "MERGE", "DELETE", "SET", "REMOVE", "DROP",
        "DETACH", "FOREACH"
    ]

    # Disallowed system/admin operations
    SYSTEM_KEYWORDS = [
        "CALL", "LOAD CSV", "APOC", "db\\.", "graph\\.", "system\\.",
        "dbms\\.", ":auto", ":begin", ":commit", ":rollback"
    ]

    # Error messages in Korean
    ERROR_MESSAGES = {
        "write_operation": "쓰기 작업이 포함되어 실행할 수 없습니다: {keywords}",
        "system_operation": "시스템 작업이 포함되어 실행할 수 없습니다: {keywords}",
        "invalid_label": "존재하지 않는 라벨이 사용되었습니다: {labels}",
        "invalid_relationship": "존재하지 않는 관계 타입이 사용되었습니다: {types}",
        "invalid_property": "존재하지 않는 속성이 사용되었습니다: {properties}",
        "depth_exceeded": "쿼리 깊이가 최대치를 초과했습니다 (최대: {max_depth})",
        "limit_exceeded": "LIMIT 값이 최대치를 초과했습니다 (최대: {max_limit})",
        "empty_query": "빈 쿼리입니다",
        "parse_error": "쿼리 구문 오류: {error}",
    }

    def __init__(self, contract_path: str, default_limit: int = 50, max_limit: int = 500, max_depth: int = 4):
        """Initialize guard with ontology contract."""
        self.default_limit = default_limit
        self.max_limit = max_limit
        self.max_depth = max_depth
        self.contract = self._load_contract(contract_path)

    def _load_contract(self, path: str) -> dict:
        """Load ontology contract from file."""
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            print(f"Warning: Could not load contract from {path}: {e}")
            return {"labels": {}, "relationships": {}}

    def validate(self, query: str) -> GuardResult:
        """Validate a Cypher query."""
        if not query or not query.strip():
            return GuardResult(
                valid=False,
                query=query,
                error_ko=self.ERROR_MESSAGES["empty_query"]
            )

        query = query.strip()
        errors = []

        # Check for write operations
        write_found = self._check_write_operations(query)
        if write_found:
            errors.append(self.ERROR_MESSAGES["write_operation"].format(keywords=", ".join(write_found)))

        # Check for system operations
        system_found = self._check_system_operations(query)
        if system_found:
            errors.append(self.ERROR_MESSAGES["system_operation"].format(keywords=", ".join(system_found)))

        # Check labels against contract
        invalid_labels = self._check_labels(query)
        if invalid_labels:
            errors.append(self.ERROR_MESSAGES["invalid_label"].format(labels=", ".join(invalid_labels)))

        # Check relationship types against contract
        invalid_rels = self._check_relationships(query)
        if invalid_rels:
            errors.append(self.ERROR_MESSAGES["invalid_relationship"].format(types=", ".join(invalid_rels)))

        # Check depth (count pattern relationships)
        depth = self._estimate_depth(query)
        if depth > self.max_depth:
            errors.append(self.ERROR_MESSAGES["depth_exceeded"].format(max_depth=self.max_depth))

        # If there are errors, return invalid
        if errors:
            return GuardResult(
                valid=False,
                query=query,
                error_ko=errors[0],
                error_details=errors
            )

        # Ensure LIMIT is present and valid
        query, limit_error = self._ensure_limit(query)
        if limit_error:
            errors.append(limit_error)
            return GuardResult(
                valid=False,
                query=query,
                error_ko=limit_error,
                error_details=errors
            )

        return GuardResult(valid=True, query=query)

    def _check_write_operations(self, query: str) -> list[str]:
        """Check for disallowed write keywords."""
        found = []
        query_upper = query.upper()
        for keyword in self.WRITE_KEYWORDS:
            # Use word boundary check
            pattern = rf'\b{keyword}\b'
            if re.search(pattern, query_upper):
                found.append(keyword)
        return found

    def _check_system_operations(self, query: str) -> list[str]:
        """Check for disallowed system keywords."""
        found = []
        for keyword in self.SYSTEM_KEYWORDS:
            pattern = rf'{keyword}'
            if re.search(pattern, query, re.IGNORECASE):
                found.append(keyword.replace("\\.", "."))
        return found

    def _check_labels(self, query: str) -> list[str]:
        """Check that all node labels exist in contract."""
        if not self.contract.get("labels"):
            return []  # No contract loaded, skip validation

        # Extract labels from patterns like (n:Label) or (:Label)
        label_pattern = r'\(\s*\w*\s*:\s*(\w+)\s*(?:\{[^}]*\})?\s*\)'
        matches = re.findall(label_pattern, query)

        valid_labels = set(self.contract["labels"].keys())
        invalid = [label for label in matches if label not in valid_labels]
        return list(set(invalid))

    def _check_relationships(self, query: str) -> list[str]:
        """Check that all relationship types exist in contract."""
        if not self.contract.get("relationships"):
            return []  # No contract loaded, skip validation

        # Extract relationship types from patterns like -[:REL_TYPE]- or -[r:REL_TYPE]-
        rel_pattern = r'\[\s*\w*\s*:\s*(\w+)\s*(?:\{[^}]*\})?\s*\]'
        matches = re.findall(rel_pattern, query)

        valid_rels = set(self.contract["relationships"].keys())
        invalid = [rel for rel in matches if rel not in valid_rels]
        return list(set(invalid))

    def _estimate_depth(self, query: str) -> int:
        """Estimate query depth by counting relationship patterns."""
        # Count relationship patterns in the query
        rel_count = len(re.findall(r'\[[\w\s:]*\]', query))
        return rel_count

    def _ensure_limit(self, query: str) -> tuple[str, Optional[str]]:
        """Ensure query has LIMIT clause, add if missing."""
        query_upper = query.upper()

        # Check if LIMIT exists
        limit_match = re.search(r'\bLIMIT\s+(\d+)', query_upper)

        if limit_match:
            limit_value = int(limit_match.group(1))
            if limit_value > self.max_limit:
                return query, self.ERROR_MESSAGES["limit_exceeded"].format(max_limit=self.max_limit)
            return query, None

        # Add default LIMIT
        # Handle cases where query ends with various clauses
        query = query.rstrip().rstrip(";")
        query = f"{query} LIMIT {self.default_limit}"
        return query, None


# Singleton instance
_guard_instance: Optional[QueryGuard] = None


def get_query_guard(contract_path: str, default_limit: int = 50, max_limit: int = 500, max_depth: int = 4) -> QueryGuard:
    """Get or create singleton QueryGuard instance."""
    global _guard_instance
    if _guard_instance is None:
        _guard_instance = QueryGuard(contract_path, default_limit, max_limit, max_depth)
    return _guard_instance

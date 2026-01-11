"""Schema Explorer - Contract-based schema information.

Provides schema information from the ontology contract file.
"""
import json
from dataclasses import dataclass
from typing import Optional
from config import get_settings


@dataclass
class PropertyInfo:
    """Property information."""
    name: str
    type: str
    description: str


@dataclass
class LabelInfo:
    """Node label information."""
    name: str
    description: str
    properties: list[PropertyInfo]


@dataclass
class RelationshipInfo:
    """Relationship type information."""
    name: str
    description: str
    source: str
    target: str
    properties: list[PropertyInfo]


class SchemaExplorer:
    """Explores ontology schema from contract file."""

    def __init__(self, contract_path: str):
        """Initialize with contract file path."""
        self.contract = self._load_contract(contract_path)

    def _load_contract(self, path: str) -> dict:
        """Load ontology contract from file."""
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            print(f"Warning: Could not load contract from {path}: {e}")
            return {"labels": {}, "relationships": {}, "examples": []}

    def get_labels(self) -> list[LabelInfo]:
        """Get all node labels with their properties."""
        labels = []
        for name, info in self.contract.get("labels", {}).items():
            properties = []
            for prop_name, prop_info in info.get("properties", {}).items():
                properties.append(PropertyInfo(
                    name=prop_name,
                    type=prop_info.get("type", "string"),
                    description=prop_info.get("description", "")
                ))
            labels.append(LabelInfo(
                name=name,
                description=info.get("description", ""),
                properties=properties
            ))
        return labels

    def get_relationships(self) -> list[RelationshipInfo]:
        """Get all relationship types with their properties."""
        relationships = []
        for name, info in self.contract.get("relationships", {}).items():
            properties = []
            for prop_name, prop_info in info.get("properties", {}).items():
                properties.append(PropertyInfo(
                    name=prop_name,
                    type=prop_info.get("type", "string"),
                    description=prop_info.get("description", "")
                ))
            relationships.append(RelationshipInfo(
                name=name,
                description=info.get("description", ""),
                source=info.get("source", ""),
                target=info.get("target", ""),
                properties=properties
            ))
        return relationships

    def get_label_properties(self, label: str) -> Optional[list[PropertyInfo]]:
        """Get properties for a specific label."""
        label_info = self.contract.get("labels", {}).get(label)
        if not label_info:
            return None
        return [
            PropertyInfo(
                name=prop_name,
                type=prop_info.get("type", "string"),
                description=prop_info.get("description", "")
            )
            for prop_name, prop_info in label_info.get("properties", {}).items()
        ]

    def get_relationship_properties(self, rel_type: str) -> Optional[list[PropertyInfo]]:
        """Get properties for a specific relationship type."""
        rel_info = self.contract.get("relationships", {}).get(rel_type)
        if not rel_info:
            return None
        return [
            PropertyInfo(
                name=prop_name,
                type=prop_info.get("type", "string"),
                description=prop_info.get("description", "")
            )
            for prop_name, prop_info in rel_info.get("properties", {}).items()
        ]

    def get_examples(self, category: Optional[str] = None) -> list[dict]:
        """Get example queries, optionally filtered by category."""
        examples = self.contract.get("examples", [])
        if category:
            return [e for e in examples if e.get("category") == category]
        return examples

    def get_categories(self) -> dict[str, str]:
        """Get category descriptions."""
        return self.contract.get("categoryDescriptions", {})

    def get_full_schema(self) -> dict:
        """Get complete schema for API response."""
        labels = {}
        for label_info in self.get_labels():
            labels[label_info.name] = {
                "description": label_info.description,
                "properties": [
                    {"name": p.name, "type": p.type, "description": p.description}
                    for p in label_info.properties
                ]
            }

        relationships = {}
        for rel_info in self.get_relationships():
            relationships[rel_info.name] = {
                "description": rel_info.description,
                "source": rel_info.source,
                "target": rel_info.target,
                "properties": [
                    {"name": p.name, "type": p.type, "description": p.description}
                    for p in rel_info.properties
                ]
            }

        return {
            "labels": labels,
            "relationships": relationships,
            "examples": self.get_examples(),
            "categories": self.get_categories(),
            "constraints": self.contract.get("constraints", {})
        }

    def get_prompt_context(self) -> str:
        """Get schema context for LLM prompt."""
        context_parts = ["## Neo4j 스키마 정보\n"]

        # Labels
        context_parts.append("### 노드 라벨")
        for label in self.get_labels():
            props = ", ".join([f"{p.name}({p.type})" for p in label.properties])
            context_parts.append(f"- {label.name}: {label.description}")
            context_parts.append(f"  속성: {props}")

        # Relationships
        context_parts.append("\n### 관계 타입")
        for rel in self.get_relationships():
            props = ", ".join([f"{p.name}({p.type})" for p in rel.properties]) if rel.properties else "없음"
            context_parts.append(f"- {rel.name}: {rel.description}")
            context_parts.append(f"  ({rel.source})-[:{rel.name}]->({rel.target})")
            if rel.properties:
                context_parts.append(f"  속성: {props}")

        # Examples - include more examples for better query generation
        context_parts.append("\n### 예시 쿼리 (반드시 이 패턴을 참고하세요)")
        for example in self.get_examples()[:25]:
            context_parts.append(f"질문: {example.get('question_ko', '')}")
            context_parts.append(f"Cypher: {example.get('cypher', '')}")
            context_parts.append("")

        return "\n".join(context_parts)


# Singleton instance
_explorer_instance: Optional[SchemaExplorer] = None


def get_schema_explorer() -> SchemaExplorer:
    """Get or create singleton SchemaExplorer instance."""
    global _explorer_instance
    if _explorer_instance is None:
        settings = get_settings()
        _explorer_instance = SchemaExplorer(settings.contract_path)
    return _explorer_instance

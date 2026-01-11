"""Neo4j Client - Read-only execution for GraphTalk.

Provides safe, read-only access to the Neo4j knowledge graph.
"""
from dataclasses import dataclass, field
from typing import Any, Optional
from neo4j import GraphDatabase, Driver
from query_guard import QueryGuard, GuardResult, get_query_guard
from config import get_settings


@dataclass
class GraphNode:
    """Represents a node for graph visualization."""
    id: str
    label: str
    properties: dict[str, Any]


@dataclass
class GraphEdge:
    """Represents an edge for graph visualization."""
    id: str
    type: str
    source: str
    target: str
    properties: dict[str, Any]


@dataclass
class QueryResult:
    """Result of a Cypher query execution."""
    success: bool
    rows: list[dict[str, Any]] = field(default_factory=list)
    graph: dict[str, list] = field(default_factory=lambda: {"nodes": [], "edges": []})
    error_ko: Optional[str] = None
    executed_cypher: str = ""


class Neo4jClient:
    """Read-only Neo4j client with query guard."""

    def __init__(self, uri: str, user: str, password: str, database: str = "neo4j"):
        """Initialize Neo4j connection."""
        self.driver: Driver = GraphDatabase.driver(uri, auth=(user, password))
        self.database = database
        settings = get_settings()
        self.guard = get_query_guard(
            settings.contract_path,
            settings.default_limit,
            settings.max_limit,
            settings.max_depth
        )

    def close(self):
        """Close the driver connection."""
        self.driver.close()

    def execute(self, cypher: str, params: Optional[dict] = None) -> QueryResult:
        """Execute a validated Cypher query."""
        # Validate query
        guard_result = self.guard.validate(cypher)
        if not guard_result.valid:
            return QueryResult(
                success=False,
                error_ko=guard_result.error_ko,
                executed_cypher=cypher
            )

        # Execute the (possibly modified) query
        try:
            with self.driver.session(database=self.database) as session:
                result = session.run(guard_result.query, params or {})
                records = list(result)

                # Convert to rows and graph format
                rows = []
                nodes_dict: dict[str, GraphNode] = {}
                edges_list: list[GraphEdge] = []

                for record in records:
                    row = {}
                    for key in record.keys():
                        value = record[key]
                        row[key], extracted_nodes, extracted_edges = self._process_value(value)
                        for node in extracted_nodes:
                            nodes_dict[node.id] = node
                        edges_list.extend(extracted_edges)
                    rows.append(row)

                graph = {
                    "nodes": [
                        {"id": n.id, "label": n.label, "properties": n.properties}
                        for n in nodes_dict.values()
                    ],
                    "edges": [
                        {"id": e.id, "type": e.type, "source": e.source, "target": e.target, "properties": e.properties}
                        for e in edges_list
                    ]
                }

                return QueryResult(
                    success=True,
                    rows=rows,
                    graph=graph,
                    executed_cypher=guard_result.query
                )

        except Exception as e:
            return QueryResult(
                success=False,
                error_ko=f"쿼리 실행 오류: {str(e)}",
                executed_cypher=guard_result.query
            )

    def _process_value(self, value: Any) -> tuple[Any, list[GraphNode], list[GraphEdge]]:
        """Process a value from Neo4j result, extracting nodes and edges."""
        nodes = []
        edges = []

        if value is None:
            return None, nodes, edges

        # Check if it's a Neo4j Node
        if hasattr(value, "element_id") and hasattr(value, "labels"):
            node = GraphNode(
                id=str(value.element_id),
                label=list(value.labels)[0] if value.labels else "Unknown",
                properties=dict(value)
            )
            nodes.append(node)
            return {"_type": "node", "id": node.id, "label": node.label, **node.properties}, nodes, edges

        # Check if it's a Neo4j Relationship
        if hasattr(value, "element_id") and hasattr(value, "type") and not hasattr(value, "labels"):
            # Try multiple ways to get start/end node IDs
            source_id = ""
            target_id = ""

            # Method 1: _start_node_element_id / _end_node_element_id (neo4j driver 5.x)
            if hasattr(value, "_start_node_element_id"):
                source_id = str(value._start_node_element_id)
            if hasattr(value, "_end_node_element_id"):
                target_id = str(value._end_node_element_id)

            # Method 2: Direct node attributes
            if not source_id and hasattr(value, "start_node") and value.start_node is not None:
                source_id = str(value.start_node.element_id)
            if not target_id and hasattr(value, "end_node") and value.end_node is not None:
                target_id = str(value.end_node.element_id)

            # Method 3: _start_node_id / _end_node_id (older drivers)
            if not source_id and hasattr(value, "_start_node_id"):
                source_id = str(value._start_node_id)
            if not target_id and hasattr(value, "_end_node_id"):
                target_id = str(value._end_node_id)

            # Method 4: nodes property
            if (not source_id or not target_id) and hasattr(value, "nodes"):
                node_list = list(value.nodes)
                if len(node_list) >= 2:
                    source_id = source_id or str(node_list[0].element_id)
                    target_id = target_id or str(node_list[1].element_id)

            edge = GraphEdge(
                id=str(value.element_id),
                type=value.type,
                source=source_id,
                target=target_id,
                properties=dict(value)
            )
            edges.append(edge)
            return {"_type": "relationship", "id": edge.id, "type": edge.type, **edge.properties}, nodes, edges

        # Check if it's a Path
        if hasattr(value, "nodes") and hasattr(value, "relationships"):
            path_data = {"_type": "path", "nodes": [], "relationships": []}
            for node in value.nodes:
                _, extracted_nodes, _ = self._process_value(node)
                nodes.extend(extracted_nodes)
                if extracted_nodes:
                    path_data["nodes"].append(extracted_nodes[0].id)
            for rel in value.relationships:
                _, _, extracted_edges = self._process_value(rel)
                edges.extend(extracted_edges)
                if extracted_edges:
                    path_data["relationships"].append(extracted_edges[0].id)
            return path_data, nodes, edges

        # Primitive types
        if isinstance(value, (int, float, str, bool)):
            return value, nodes, edges

        # List
        if isinstance(value, list):
            processed_list = []
            for item in value:
                processed_item, item_nodes, item_edges = self._process_value(item)
                processed_list.append(processed_item)
                nodes.extend(item_nodes)
                edges.extend(item_edges)
            return processed_list, nodes, edges

        # Dict
        if isinstance(value, dict):
            processed_dict = {}
            for k, v in value.items():
                processed_v, v_nodes, v_edges = self._process_value(v)
                processed_dict[k] = processed_v
                nodes.extend(v_nodes)
                edges.extend(v_edges)
            return processed_dict, nodes, edges

        # Default: convert to string
        return str(value), nodes, edges

    def expand_node(self, node_id: str, depth: int = 1, limit: int = 50) -> QueryResult:
        """Expand neighbors of a node."""
        # Validate depth and limit
        settings = get_settings()
        depth = min(depth, settings.max_depth)
        limit = min(limit, settings.max_limit)

        cypher = f"""
        MATCH (n)
        WHERE elementId(n) = $nodeId
        MATCH path = (n)-[r*1..{depth}]-(neighbor)
        RETURN path
        LIMIT {limit}
        """
        return self.execute(cypher, {"nodeId": node_id})

    def get_schema_info(self) -> dict:
        """Get schema information from Neo4j."""
        try:
            with self.driver.session(database=self.database) as session:
                # Get labels
                labels_result = session.run("CALL db.labels()")
                labels = [record["label"] for record in labels_result]

                # Get relationship types
                rels_result = session.run("CALL db.relationshipTypes()")
                relationships = [record["relationshipType"] for record in rels_result]

                return {
                    "labels": labels,
                    "relationships": relationships
                }
        except Exception as e:
            return {"error": str(e)}


# Singleton instance
_client_instance: Optional[Neo4jClient] = None


def get_neo4j_client() -> Neo4jClient:
    """Get or create singleton Neo4j client."""
    global _client_instance
    if _client_instance is None:
        settings = get_settings()
        _client_instance = Neo4jClient(
            uri=settings.neo4j_uri,
            user=settings.neo4j_user,
            password=settings.neo4j_password,
            database=settings.neo4j_database
        )
    return _client_instance

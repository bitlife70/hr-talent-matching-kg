"""GraphTalk Backend - FastAPI Application.

Korean NL to Neo4j Cypher query explorer with explainability.
"""
from contextlib import asynccontextmanager
from typing import Optional
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from config import get_settings
from schemas import (
    ChatRequest, ChatResponse, GraphData, GraphNode, GraphEdge,
    SchemaResponse,
    ExpandRequest, ExpandResponse,
    NoteCreateRequest, NoteUpdateRequest, NoteResponse, NotesListResponse,
    HealthResponse
)
from neo4j_client import get_neo4j_client
from schema_explorer import get_schema_explorer
from nl_to_cypher import get_nl_to_cypher_pipeline
from notes_db import get_notes_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    # Startup
    print("GraphTalk Backend starting...")
    yield
    # Shutdown
    try:
        get_neo4j_client().close()
    except Exception:
        pass
    print("GraphTalk Backend shutdown.")


app = FastAPI(
    title="GraphTalk API",
    description="Korean NL to Neo4j Cypher query explorer",
    version="1.0.0",
    lifespan=lifespan
)

# CORS configuration
settings = get_settings()
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    neo4j_status = "healthy"
    notes_db_status = "healthy"

    try:
        client = get_neo4j_client()
        client.get_schema_info()
    except Exception as e:
        neo4j_status = f"unhealthy: {str(e)}"

    try:
        notes_db = get_notes_db()
        notes_db.get_notes(limit=1)
    except Exception as e:
        notes_db_status = f"unhealthy: {str(e)}"

    return HealthResponse(
        status="healthy" if "unhealthy" not in neo4j_status and "unhealthy" not in notes_db_status else "degraded",
        neo4j=neo4j_status,
        notes_db=notes_db_status
    )


@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Process natural language query and return results.

    Converts Korean question to Cypher, executes it safely, and returns
    results with full explainability.
    """
    try:
        # Generate Cypher from natural language
        pipeline = get_nl_to_cypher_pipeline()
        generation_result = pipeline.generate(request.message, request.topK)

        if not generation_result.success:
            return ChatResponse(
                interpretation_ko="쿼리 생성에 실패했습니다.",
                cypher="",
                rows=[],
                graph=GraphData(),
                why=[],
                error=generation_result.error_ko
            )

        # Execute the query
        client = get_neo4j_client()
        query_result = client.execute(
            generation_result.cypher,
            generation_result.params
        )

        if not query_result.success:
            return ChatResponse(
                interpretation_ko=generation_result.interpretation_ko,
                cypher=generation_result.cypher,
                params=generation_result.params,
                rows=[],
                graph=GraphData(),
                why=generation_result.explanation_ko,
                error=query_result.error_ko
            )

        # Build graph data
        graph_data = GraphData(
            nodes=[GraphNode(**n) for n in query_result.graph.get("nodes", [])],
            edges=[GraphEdge(**e) for e in query_result.graph.get("edges", [])]
        )

        return ChatResponse(
            interpretation_ko=generation_result.interpretation_ko,
            cypher=query_result.executed_cypher,
            params=generation_result.params,
            rows=query_result.rows,
            graph=graph_data,
            why=generation_result.explanation_ko
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/schema", response_model=SchemaResponse)
async def get_schema():
    """Get ontology schema information.

    Returns node labels, relationship types, properties, and example queries
    from the ontology contract.
    """
    try:
        explorer = get_schema_explorer()
        schema = explorer.get_full_schema()
        return SchemaResponse(**schema)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/schema/graph")
async def get_schema_graph():
    """Get schema structure as ERD-style graph visualization.

    Returns meta-nodes for each node type and edges representing
    relationship types between them (like an ERD diagram).
    """
    try:
        from neo4j import GraphDatabase
        from config import get_settings

        settings = get_settings()
        driver = GraphDatabase.driver(
            settings.neo4j_uri,
            auth=(settings.neo4j_user, settings.neo4j_password)
        )

        # Get ontology contract for descriptions
        explorer = get_schema_explorer()
        schema = explorer.get_full_schema()

        with driver.session() as session:
            # Query to get the schema structure (node types and relationship types)
            result = session.run("""
                MATCH (a)-[r]->(b)
                WITH labels(a)[0] AS sourceLabel, type(r) AS relType, labels(b)[0] AS targetLabel
                RETURN DISTINCT sourceLabel, relType, targetLabel
            """)

            node_labels = set()
            relationships = []

            for record in result:
                source_label = record["sourceLabel"]
                rel_type = record["relType"]
                target_label = record["targetLabel"]

                if source_label and target_label and rel_type:
                    node_labels.add(source_label)
                    node_labels.add(target_label)
                    relationships.append({
                        "source": source_label,
                        "target": target_label,
                        "type": rel_type
                    })

            # Get node counts for each label
            count_result = session.run("""
                MATCH (n)
                WITH labels(n)[0] AS label, count(n) AS cnt
                RETURN label, cnt
            """)
            label_counts = {}
            for record in count_result:
                label_counts[record["label"]] = record["cnt"]

        driver.close()

        # Create meta-nodes (one per node type)
        meta_nodes = []
        for label in sorted(node_labels):
            label_info = schema.get("labels", {}).get(label, {})
            description = label_info.get("description", label)
            properties = label_info.get("properties", [])
            prop_names = [p.get("name", "") for p in properties] if properties else []

            meta_nodes.append({
                "id": f"schema:{label}",
                "label": label,
                "properties": {
                    "name": label,
                    "description": description,
                    "count": label_counts.get(label, 0),
                    "props": ", ".join(prop_names[:4]) + ("..." if len(prop_names) > 4 else ""),
                    "_isSchemaNode": True
                }
            })

        # Create edges between meta-nodes
        meta_edges = []
        for idx, rel in enumerate(relationships):
            rel_info = schema.get("relationships", {}).get(rel["type"], {})
            description = rel_info.get("description", rel["type"])

            meta_edges.append({
                "id": f"schema-rel-{idx}",
                "type": rel["type"],
                "source": f"schema:{rel['source']}",
                "target": f"schema:{rel['target']}",
                "properties": {
                    "description": description,
                    "_isSchemaEdge": True
                }
            })

        return {
            "graph": {
                "nodes": meta_nodes,
                "edges": meta_edges
            },
            "stats": {
                "nodeCount": len(meta_nodes),
                "edgeCount": len(meta_edges),
                "nodeTypes": sorted(list(node_labels)),
                "edgeTypes": sorted(list(set(r["type"] for r in relationships)))
            },
            "isSchemaGraph": True
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/expand", response_model=ExpandResponse)
async def expand_node(request: ExpandRequest):
    """Expand neighbors of a node.

    Returns connected nodes and relationships for graph visualization.
    """
    try:
        client = get_neo4j_client()
        result = client.expand_node(
            request.nodeId,
            request.depth,
            request.limit
        )

        if not result.success:
            return ExpandResponse(
                graph=GraphData(),
                error=result.error_ko
            )

        graph_data = GraphData(
            nodes=[GraphNode(**n) for n in result.graph.get("nodes", [])],
            edges=[GraphEdge(**e) for e in result.graph.get("edges", [])]
        )

        return ExpandResponse(graph=graph_data)

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/notes", response_model=NoteResponse)
async def create_note(request: NoteCreateRequest):
    """Create a new note attached to a node or relationship."""
    try:
        notes_db = get_notes_db()
        note = notes_db.create_note(
            target_type=request.targetType,
            target_id=request.targetId,
            target_label=request.targetLabel,
            content=request.content,
            author=request.author
        )
        return NoteResponse(**note)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/notes", response_model=NotesListResponse)
async def get_notes(
    targetType: Optional[str] = Query(None, pattern="^(node|relationship)$"),
    targetId: Optional[str] = Query(None),
    targetLabel: Optional[str] = Query(None),
    limit: int = Query(100, ge=1, le=500)
):
    """Get notes with optional filters."""
    try:
        notes_db = get_notes_db()
        notes = notes_db.get_notes(
            target_type=targetType,
            target_id=targetId,
            target_label=targetLabel,
            limit=limit
        )
        return NotesListResponse(
            notes=[NoteResponse(**n) for n in notes],
            total=len(notes)
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/notes/{note_id}", response_model=NoteResponse)
async def get_note(note_id: int):
    """Get a specific note by ID."""
    try:
        notes_db = get_notes_db()
        note = notes_db.get_note_by_id(note_id)
        if not note:
            raise HTTPException(status_code=404, detail="노트를 찾을 수 없습니다.")
        return NoteResponse(**note)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.put("/api/notes/{note_id}", response_model=NoteResponse)
async def update_note(note_id: int, request: NoteUpdateRequest):
    """Update a note's content."""
    try:
        notes_db = get_notes_db()
        note = notes_db.update_note(note_id, request.content)
        if not note:
            raise HTTPException(status_code=404, detail="노트를 찾을 수 없습니다.")
        return NoteResponse(**note)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/notes/{note_id}")
async def delete_note(note_id: int):
    """Delete a note."""
    try:
        notes_db = get_notes_db()
        if not notes_db.delete_note(note_id):
            raise HTTPException(status_code=404, detail="노트를 찾을 수 없습니다.")
        return {"success": True}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8001,
        reload=True
    )

"""Pydantic schemas for GraphTalk API."""
from typing import Optional, Any
from pydantic import BaseModel, Field


# Chat API
class ChatRequest(BaseModel):
    """Chat request payload."""
    message: str = Field(..., description="한국어 질문")
    sessionId: Optional[str] = Field(None, description="세션 ID (옵션)")
    topK: int = Field(50, ge=1, le=500, description="최대 결과 수")


class GraphNode(BaseModel):
    """Graph node for visualization."""
    id: str
    label: str
    properties: dict[str, Any] = Field(default_factory=dict)


class GraphEdge(BaseModel):
    """Graph edge for visualization."""
    id: str
    type: str
    source: str
    target: str
    properties: dict[str, Any] = Field(default_factory=dict)


class GraphData(BaseModel):
    """Graph data for visualization."""
    nodes: list[GraphNode] = Field(default_factory=list)
    edges: list[GraphEdge] = Field(default_factory=list)


class ChatResponse(BaseModel):
    """Chat response payload."""
    interpretation_ko: str = Field(..., description="질문 해석 (한국어)")
    cypher: str = Field(..., description="생성된 Cypher 쿼리")
    params: dict[str, Any] = Field(default_factory=dict, description="쿼리 파라미터")
    rows: list[dict[str, Any]] = Field(default_factory=list, description="테이블 형태 결과")
    graph: GraphData = Field(default_factory=GraphData, description="그래프 시각화 데이터")
    why: list[str] = Field(default_factory=list, description="쿼리 설명")
    error: Optional[str] = Field(None, description="오류 메시지 (실패 시)")


# Schema API
class PropertySchema(BaseModel):
    """Property schema information."""
    name: str
    type: str
    description: str


class LabelSchema(BaseModel):
    """Node label schema information."""
    name: str
    description: str
    properties: list[PropertySchema]


class RelationshipSchema(BaseModel):
    """Relationship type schema information."""
    name: str
    description: str
    source: str
    target: str
    properties: list[PropertySchema]


class SchemaResponse(BaseModel):
    """Schema response payload."""
    labels: dict[str, Any] = Field(..., description="노드 라벨 정보")
    relationships: dict[str, Any] = Field(..., description="관계 타입 정보")
    examples: list[dict] = Field(default_factory=list, description="예시 쿼리")
    categories: dict[str, str] = Field(default_factory=dict, description="카테고리 설명")
    constraints: dict[str, Any] = Field(default_factory=dict, description="제약 조건")


# Expand API
class ExpandRequest(BaseModel):
    """Node expansion request."""
    nodeId: str = Field(..., description="확장할 노드 ID")
    depth: int = Field(1, ge=1, le=4, description="확장 깊이")
    limit: int = Field(50, ge=1, le=500, description="최대 결과 수")


class ExpandResponse(BaseModel):
    """Node expansion response."""
    graph: GraphData = Field(..., description="확장된 그래프 데이터")
    error: Optional[str] = Field(None, description="오류 메시지")


# Notes API
class NoteCreateRequest(BaseModel):
    """Note creation request."""
    targetType: str = Field(..., pattern="^(node|relationship)$", description="대상 타입")
    targetId: str = Field(..., description="대상 Neo4j element ID")
    targetLabel: Optional[str] = Field(None, description="노드 라벨 또는 관계 타입")
    content: str = Field(..., min_length=1, description="노트 내용")
    author: Optional[str] = Field(None, description="작성자")


class NoteUpdateRequest(BaseModel):
    """Note update request."""
    content: str = Field(..., min_length=1, description="수정된 노트 내용")


class NoteResponse(BaseModel):
    """Note response."""
    id: int
    targetType: str
    targetId: str
    targetLabel: Optional[str]
    content: str
    author: Optional[str]
    createdAt: Optional[str]
    updatedAt: Optional[str]


class NotesListResponse(BaseModel):
    """Notes list response."""
    notes: list[NoteResponse]
    total: int


# Health check
class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    neo4j: str
    notes_db: str

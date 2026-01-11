// API Types for GraphTalk

export interface GraphNode {
  id: string;
  label: string;
  properties: Record<string, unknown>;
}

export interface GraphEdge {
  id: string;
  type: string;
  source: string;
  target: string;
  properties: Record<string, unknown>;
}

export interface GraphData {
  nodes: GraphNode[];
  edges: GraphEdge[];
}

// Chat API
export interface ChatRequest {
  message: string;
  sessionId?: string;
  topK?: number;
}

export interface ChatResponse {
  interpretation_ko: string;
  cypher: string;
  params: Record<string, unknown>;
  rows: Record<string, unknown>[];
  graph: GraphData;
  why: string[];
  error?: string;
}

// Schema API
export interface PropertySchema {
  name: string;
  type: string;
  description: string;
}

export interface LabelSchema {
  description: string;
  properties: PropertySchema[];
}

export interface RelationshipSchema {
  description: string;
  source: string;
  target: string;
  properties: PropertySchema[];
}

export interface SchemaResponse {
  labels: Record<string, LabelSchema>;
  relationships: Record<string, RelationshipSchema>;
  examples: Array<{
    question_ko: string;
    cypher: string;
    category: string;
  }>;
  categories: Record<string, string>;
  constraints: {
    readonly: boolean;
    defaultLimit: number;
    maxLimit: number;
    maxDepth: number;
  };
}

// Notes API
export interface Note {
  id: number;
  targetType: 'node' | 'relationship';
  targetId: string;
  targetLabel?: string;
  content: string;
  author?: string;
  createdAt?: string;
  updatedAt?: string;
}

export interface NoteCreateRequest {
  targetType: 'node' | 'relationship';
  targetId: string;
  targetLabel?: string;
  content: string;
  author?: string;
}

// Chat Message for UI
export interface ChatMessage {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: Date;
  response?: ChatResponse;
}

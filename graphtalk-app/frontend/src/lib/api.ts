// API Client for GraphTalk Backend

import type {
  ChatRequest,
  ChatResponse,
  SchemaResponse,
  Note,
  NoteCreateRequest,
  GraphData,
} from '@/types';

const API_BASE = '/api';

async function fetchAPI<T>(
  endpoint: string,
  options?: RequestInit
): Promise<T> {
  const response = await fetch(`${API_BASE}${endpoint}`, {
    headers: {
      'Content-Type': 'application/json',
      ...options?.headers,
    },
    ...options,
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Unknown error' }));
    throw new Error(error.detail || `API Error: ${response.status}`);
  }

  return response.json();
}

// Chat API
export async function sendChatMessage(request: ChatRequest): Promise<ChatResponse> {
  return fetchAPI<ChatResponse>('/chat', {
    method: 'POST',
    body: JSON.stringify(request),
  });
}

// Schema API
export async function getSchema(): Promise<SchemaResponse> {
  return fetchAPI<SchemaResponse>('/schema');
}

// Schema Graph API - returns ontology structure as graph
export interface SchemaGraphResponse {
  graph: GraphData;
  stats: {
    nodeCount: number;
    edgeCount: number;
    nodeTypes: string[];
    edgeTypes: string[];
  };
}

export async function getSchemaGraph(): Promise<SchemaGraphResponse> {
  return fetchAPI<SchemaGraphResponse>('/schema/graph');
}

// Expand API
export async function expandNode(
  nodeId: string,
  depth: number = 1,
  limit: number = 50
): Promise<{ graph: GraphData; error?: string }> {
  return fetchAPI('/expand', {
    method: 'POST',
    body: JSON.stringify({ nodeId, depth, limit }),
  });
}

// Notes API
export async function createNote(request: NoteCreateRequest): Promise<Note> {
  return fetchAPI<Note>('/notes', {
    method: 'POST',
    body: JSON.stringify(request),
  });
}

export async function getNotes(params?: {
  targetType?: string;
  targetId?: string;
  targetLabel?: string;
  limit?: number;
}): Promise<{ notes: Note[]; total: number }> {
  const searchParams = new URLSearchParams();
  if (params?.targetType) searchParams.set('targetType', params.targetType);
  if (params?.targetId) searchParams.set('targetId', params.targetId);
  if (params?.targetLabel) searchParams.set('targetLabel', params.targetLabel);
  if (params?.limit) searchParams.set('limit', params.limit.toString());

  const query = searchParams.toString();
  return fetchAPI(`/notes${query ? `?${query}` : ''}`);
}

export async function updateNote(noteId: number, content: string): Promise<Note> {
  return fetchAPI<Note>(`/notes/${noteId}`, {
    method: 'PUT',
    body: JSON.stringify({ content }),
  });
}

export async function deleteNote(noteId: number): Promise<void> {
  await fetchAPI(`/notes/${noteId}`, {
    method: 'DELETE',
  });
}

// Health API
export async function checkHealth(): Promise<{
  status: string;
  neo4j: string;
  notes_db: string;
}> {
  return fetchAPI('/health');
}

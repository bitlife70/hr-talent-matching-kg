// Zustand Store for GraphTalk State Management

import { create } from 'zustand';
import type {
  ChatMessage,
  ChatResponse,
  SchemaResponse,
  GraphNode,
  GraphEdge,
  Note,
} from '@/types';

interface ChatState {
  messages: ChatMessage[];
  isLoading: boolean;
  addMessage: (message: ChatMessage) => void;
  updateLastMessage: (response: ChatResponse) => void;
  setLoading: (loading: boolean) => void;
  clearMessages: () => void;
}

export const useChatStore = create<ChatState>((set) => ({
  messages: [],
  isLoading: false,
  addMessage: (message) =>
    set((state) => ({ messages: [...state.messages, message] })),
  updateLastMessage: (response) =>
    set((state) => {
      const messages = [...state.messages];
      const lastMessage = messages[messages.length - 1];
      if (lastMessage?.role === 'assistant') {
        lastMessage.response = response;
      }
      return { messages };
    }),
  setLoading: (isLoading) => set({ isLoading }),
  clearMessages: () => set({ messages: [] }),
}));

interface SchemaState {
  schema: SchemaResponse | null;
  isLoading: boolean;
  error: string | null;
  setSchema: (schema: SchemaResponse) => void;
  setLoading: (loading: boolean) => void;
  setError: (error: string | null) => void;
}

export const useSchemaStore = create<SchemaState>((set) => ({
  schema: null,
  isLoading: false,
  error: null,
  setSchema: (schema) => set({ schema, error: null }),
  setLoading: (isLoading) => set({ isLoading }),
  setError: (error) => set({ error }),
}));

interface GraphState {
  nodes: GraphNode[];
  edges: GraphEdge[];
  selectedNode: GraphNode | null;
  selectedEdge: GraphEdge | null;
  setGraph: (nodes: GraphNode[], edges: GraphEdge[]) => void;
  addToGraph: (nodes: GraphNode[], edges: GraphEdge[]) => void;
  selectNode: (node: GraphNode | null) => void;
  selectEdge: (edge: GraphEdge | null) => void;
  clearGraph: () => void;
}

export const useGraphStore = create<GraphState>((set) => ({
  nodes: [],
  edges: [],
  selectedNode: null,
  selectedEdge: null,
  setGraph: (nodes, edges) => set({ nodes, edges }),
  addToGraph: (newNodes, newEdges) =>
    set((state) => {
      // Merge avoiding duplicates
      const nodeIds = new Set(state.nodes.map((n) => n.id));
      const edgeIds = new Set(state.edges.map((e) => e.id));
      const uniqueNodes = newNodes.filter((n) => !nodeIds.has(n.id));
      const uniqueEdges = newEdges.filter((e) => !edgeIds.has(e.id));
      return {
        nodes: [...state.nodes, ...uniqueNodes],
        edges: [...state.edges, ...uniqueEdges],
      };
    }),
  selectNode: (selectedNode) => set({ selectedNode, selectedEdge: null }),
  selectEdge: (selectedEdge) => set({ selectedEdge, selectedNode: null }),
  clearGraph: () =>
    set({ nodes: [], edges: [], selectedNode: null, selectedEdge: null }),
}));

interface NotesState {
  notes: Note[];
  isLoading: boolean;
  setNotes: (notes: Note[]) => void;
  addNote: (note: Note) => void;
  updateNote: (noteId: number, content: string) => void;
  removeNote: (noteId: number) => void;
  setLoading: (loading: boolean) => void;
}

export const useNotesStore = create<NotesState>((set) => ({
  notes: [],
  isLoading: false,
  setNotes: (notes) => set({ notes }),
  addNote: (note) => set((state) => ({ notes: [note, ...state.notes] })),
  updateNote: (noteId, content) =>
    set((state) => ({
      notes: state.notes.map((n) =>
        n.id === noteId ? { ...n, content, updatedAt: new Date().toISOString() } : n
      ),
    })),
  removeNote: (noteId) =>
    set((state) => ({ notes: state.notes.filter((n) => n.id !== noteId) })),
  setLoading: (isLoading) => set({ isLoading }),
}));

// UI State
interface UIState {
  activeTab: 'table' | 'graph' | 'raw' | 'cypher';
  sidebarOpen: boolean;
  rightPanelOpen: boolean;
  darkMode: boolean;
  setActiveTab: (tab: 'table' | 'graph' | 'raw' | 'cypher') => void;
  toggleSidebar: () => void;
  toggleRightPanel: () => void;
  toggleDarkMode: () => void;
  setDarkMode: (dark: boolean) => void;
}

export const useUIStore = create<UIState>((set) => ({
  activeTab: 'table',
  sidebarOpen: true,
  rightPanelOpen: true,
  darkMode: false,
  setActiveTab: (activeTab) => set({ activeTab }),
  toggleSidebar: () => set((state) => ({ sidebarOpen: !state.sidebarOpen })),
  toggleRightPanel: () =>
    set((state) => ({ rightPanelOpen: !state.rightPanelOpen })),
  toggleDarkMode: () => set((state) => ({ darkMode: !state.darkMode })),
  setDarkMode: (darkMode) => set({ darkMode }),
}));

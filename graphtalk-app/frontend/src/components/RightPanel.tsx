'use client';

import { useState, useEffect } from 'react';
import { useGraphStore, useNotesStore } from '@/lib/store';
import { getNotes, createNote, expandNode } from '@/lib/api';
import type { Note, NoteCreateRequest } from '@/types';
import {
  XMarkIcon,
  PlusIcon,
  ArrowsPointingOutIcon,
  DocumentTextIcon,
  ClockIcon,
} from '@heroicons/react/24/outline';
import { cn } from '@/lib/utils';
import HelpTooltip from './HelpTooltip';

export default function RightPanel() {
  const { selectedNode, selectedEdge, selectNode, selectEdge, addToGraph } = useGraphStore();
  const { notes, setNotes, addNote, setLoading: setNotesLoading } = useNotesStore();
  const [newNoteContent, setNewNoteContent] = useState('');
  const [isExpanding, setIsExpanding] = useState(false);

  useEffect(() => {
    async function loadNotes() {
      const targetId = selectedNode?.id || selectedEdge?.id;
      const targetType = selectedNode ? 'node' : selectedEdge ? 'relationship' : null;

      if (!targetId || !targetType) {
        setNotes([]);
        return;
      }

      setNotesLoading(true);
      try {
        const result = await getNotes({ targetType, targetId });
        setNotes(result.notes);
      } catch (error) {
        console.error('Failed to load notes:', error);
      } finally {
        setNotesLoading(false);
      }
    }
    loadNotes();
  }, [selectedNode, selectedEdge, setNotes, setNotesLoading]);

  const handleCreateNote = async () => {
    if (!newNoteContent.trim()) return;

    const targetId = selectedNode?.id || selectedEdge?.id;
    const targetType = selectedNode ? 'node' : 'relationship';
    const targetLabel = selectedNode?.label || selectedEdge?.type;

    if (!targetId) return;

    try {
      const request: NoteCreateRequest = {
        targetType: targetType as 'node' | 'relationship',
        targetId,
        targetLabel,
        content: newNoteContent.trim(),
      };
      const note = await createNote(request);
      addNote(note);
      setNewNoteContent('');
    } catch (error) {
      console.error('Failed to create note:', error);
    }
  };

  const handleExpand = async () => {
    if (!selectedNode) return;

    setIsExpanding(true);
    try {
      const result = await expandNode(selectedNode.id, 1, 20);
      if (!result.error && result.graph) {
        addToGraph(result.graph.nodes, result.graph.edges);
      }
    } catch (error) {
      console.error('Failed to expand node:', error);
    } finally {
      setIsExpanding(false);
    }
  };

  if (!selectedNode && !selectedEdge) {
    return (
      <div className="h-full flex flex-col items-center justify-center p-8 text-center text-muted-foreground bg-muted/5">
        <div className="w-16 h-16 rounded-full bg-muted/20 flex items-center justify-center mb-4">
          <ArrowsPointingOutIcon className="w-8 h-8 opacity-50" />
        </div>
        <div className="flex items-center gap-2 mb-1">
          <h3 className="font-semibold text-foreground">상세 정보</h3>
          <HelpTooltip
            title="상세 정보 패널"
            content={
              <div className="space-y-2">
                <p>선택한 노드/관계의 세부 정보를 표시합니다.</p>
                <p><strong>노드 선택:</strong> 그래프에서 클릭</p>
                <p><strong>확장:</strong> 연결된 노드 추가 로드</p>
                <p><strong>노트:</strong> 메모를 남겨 협업</p>
              </div>
            }
          />
        </div>
        <p className="text-sm max-w-[200px]">
          그래프에서 노드나 관계를 선택하여 속성과 노트를 확인하세요.
        </p>
      </div>
    );
  }

  const selected = selectedNode || selectedEdge;
  const isNode = !!selectedNode;
  const type = isNode ? selectedNode?.label : selectedEdge?.type;

  return (
    <div className="h-full flex flex-col bg-background">
      {/* Header */}
      <div className="px-6 py-4 border-b flex items-center justify-between sticky top-0 bg-background/95 backdrop-blur z-10">
        <div>
          <div className="text-xs font-medium text-muted-foreground mb-1 uppercase tracking-wider">
            {isNode ? 'Node Details' : 'Relationship Details'}
          </div>
          <div className="flex items-center gap-2">
            <span className={cn(
              "text-xs font-medium px-2.5 py-1 rounded-full ring-1 ring-inset",
              isNode 
                ? "bg-blue-50 text-blue-700 ring-blue-700/10 dark:bg-blue-400/10 dark:text-blue-400 dark:ring-blue-400/20"
                : "bg-purple-50 text-purple-700 ring-purple-700/10 dark:bg-purple-400/10 dark:text-purple-400 dark:ring-purple-400/20"
            )}>
              {type}
            </span>
            <span className="text-sm font-semibold truncate max-w-[150px]">
              {selected?.id}
            </span>
          </div>
        </div>
        <button
          onClick={() => {
            selectNode(null);
            selectEdge(null);
          }}
          className="p-2 hover:bg-accent rounded-full transition-colors"
        >
          <XMarkIcon className="w-5 h-5 text-muted-foreground" />
        </button>
      </div>

      <div className="flex-1 overflow-y-auto">
        {/* Properties */}
        <div className="p-6 border-b">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-sm font-semibold text-foreground">Properties</h3>
            {isNode && (
              <button
                onClick={handleExpand}
                disabled={isExpanding}
                className="text-xs flex items-center gap-1.5 text-primary hover:text-primary/80 transition-colors disabled:opacity-50"
              >
                <ArrowsPointingOutIcon className="w-3.5 h-3.5" />
                {isExpanding ? 'Expanding...' : 'Expand Neighbors'}
              </button>
            )}
          </div>
          
          <div className="grid gap-3">
            {selected && Object.entries(selected.properties || {}).map(([key, value]) => (
              <div key={key} className="group">
                <div className="text-xs font-medium text-muted-foreground mb-1">{key}</div>
                <div className="text-sm text-foreground bg-muted/30 p-2.5 rounded-md border border-transparent group-hover:border-border transition-colors break-all">
                  {typeof value === 'object' ? JSON.stringify(value) : String(value)}
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Notes Section */}
        <div className="p-6 bg-muted/5 min-h-[300px]">
          <h3 className="text-sm font-semibold text-foreground mb-4 flex items-center gap-2">
            <DocumentTextIcon className="w-4 h-4" />
            Notes <span className="text-muted-foreground font-normal">({notes.length})</span>
          </h3>

          <div className="mb-6">
            <div className="relative">
              <textarea
                value={newNoteContent}
                onChange={(e) => setNewNoteContent(e.target.value)}
                placeholder="이 항목에 대한 메모를 남기세요..."
                className="w-full text-sm border bg-background rounded-xl px-4 py-3 min-h-[100px] focus:outline-none focus:ring-2 focus:ring-primary/20 focus:border-primary resize-none transition-all shadow-sm"
              />
              <div className="absolute bottom-2 right-2">
                <button
                  onClick={handleCreateNote}
                  disabled={!newNoteContent.trim()}
                  className="p-1.5 bg-primary text-primary-foreground rounded-lg hover:bg-primary/90 disabled:opacity-50 disabled:cursor-not-allowed transition-all shadow-sm"
                >
                  <PlusIcon className="w-4 h-4" />
                </button>
              </div>
            </div>
          </div>

          <div className="space-y-3">
            {notes.map((note) => (
              <NoteCard key={note.id} note={note} />
            ))}
            {notes.length === 0 && (
              <div className="text-center py-8 text-muted-foreground text-xs border border-dashed rounded-xl">
                아직 작성된 노트가 없습니다.
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

function NoteCard({ note }: { note: Note }) {
  return (
    <div className="p-4 bg-background border rounded-xl shadow-sm hover:shadow-md transition-shadow group">
      <p className="text-sm text-foreground whitespace-pre-wrap leading-relaxed mb-3">
        {note.content}
      </p>
      <div className="flex items-center justify-between text-xs text-muted-foreground border-t pt-3 mt-3">
        <div className="flex items-center gap-1.5">
          <div className="w-5 h-5 rounded-full bg-accent/10 flex items-center justify-center text-accent font-bold text-[10px]">
            {(note.author || 'A')[0].toUpperCase()}
          </div>
          <span>{note.author || 'Anonymous'}</span>
        </div>
        <div className="flex items-center gap-1">
          <ClockIcon className="w-3 h-3" />
          <time>
            {note.createdAt
              ? new Date(note.createdAt).toLocaleDateString('ko-KR', {
                  month: 'short',
                  day: 'numeric',
                  hour: '2-digit',
                  minute: '2-digit',
                })
              : ''}
          </time>
        </div>
      </div>
    </div>
  );
}
'use client';

import { useState, useEffect } from 'react';
import type { ChatResponse } from '@/types';
import GraphView from './GraphView';
import {
  TableCellsIcon,
  CubeIcon,
  CodeBracketIcon,
  DocumentTextIcon,
  XMarkIcon,
} from '@heroicons/react/24/outline';
import { cn } from '@/lib/utils';

interface ResultTabsProps {
  response: ChatResponse;
}

type TabType = 'table' | 'graph' | 'raw' | 'cypher';

interface TabItem {
  id: TabType;
  label: string;
  icon: React.ElementType;
  count?: number;
}

export default function ResultTabs({ response }: ResultTabsProps) {
  const [activeTab, setActiveTab] = useState<TabType>('table');
  const [isFullscreen, setIsFullscreen] = useState(false);

  useEffect(() => {
    if (response.graph && response.graph.nodes.length > 0) {
      setActiveTab('graph');
    }
  }, [response]);

  // Close fullscreen on Escape key
  useEffect(() => {
    const handleEscape = (e: KeyboardEvent) => {
      if (e.key === 'Escape' && isFullscreen) {
        setIsFullscreen(false);
      }
    };
    window.addEventListener('keydown', handleEscape);
    return () => window.removeEventListener('keydown', handleEscape);
  }, [isFullscreen]);

  // Prevent body scroll when fullscreen
  useEffect(() => {
    if (isFullscreen) {
      document.body.style.overflow = 'hidden';
    } else {
      document.body.style.overflow = '';
    }
    return () => {
      document.body.style.overflow = '';
    };
  }, [isFullscreen]);

  const tabs: TabItem[] = [
    { id: 'table', label: 'Table', icon: TableCellsIcon, count: response.rows.length },
    { id: 'graph', label: 'Graph', icon: CubeIcon, count: response.graph?.nodes.length || 0 },
    { id: 'raw', label: 'JSON', icon: DocumentTextIcon },
    { id: 'cypher', label: 'Cypher', icon: CodeBracketIcon },
  ];

  return (
    <div className="border rounded-xl bg-card overflow-hidden shadow-sm">
      {/* Tabs Header */}
      <div className="flex items-center border-b bg-muted/30 px-2 pt-2">
        {tabs.map((tab) => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id)}
            className={cn(
              "flex items-center gap-2 px-4 py-2.5 text-sm font-medium transition-all relative rounded-t-lg",
              activeTab === tab.id
                ? "bg-card text-foreground shadow-[0_-1px_2px_rgba(0,0,0,0.05)] after:absolute after:bottom-[-1px] after:left-0 after:right-0 after:h-[1px] after:bg-card"
                : "text-muted-foreground hover:text-foreground hover:bg-muted/50"
            )}
          >
            <tab.icon className="w-4 h-4" />
            {tab.label}
            {tab.count !== undefined && tab.count > 0 && (
              <span className={cn(
                "ml-1 text-[10px] px-1.5 py-0.5 rounded-full",
                activeTab === tab.id
                  ? "bg-primary/10 text-primary"
                  : "bg-muted text-muted-foreground"
              )}>
                {tab.count}
              </span>
            )}
          </button>
        ))}
      </div>

      {/* Tab Content */}
      <div className={cn(
        "bg-card",
        activeTab === 'graph' ? "h-[500px]" : "max-h-[500px] overflow-auto"
      )}>
        {activeTab === 'table' && <TableView rows={response.rows} />}
        {activeTab === 'graph' && (
          <GraphView
            nodes={response.graph?.nodes || []}
            edges={response.graph?.edges || []}
            height={500}
            onToggleFullscreen={() => setIsFullscreen(true)}
          />
        )}
        {activeTab === 'raw' && <RawView rows={response.rows} />}
        {activeTab === 'cypher' && <CypherView cypher={response.cypher} params={response.params} />}
      </div>

      {/* Fullscreen Modal */}
      {isFullscreen && (
        <div className="fixed inset-0 z-50 bg-black/90 backdrop-blur-sm animate-in fade-in duration-200">
          {/* Close button */}
          <button
            onClick={() => setIsFullscreen(false)}
            className="absolute top-4 right-4 z-50 p-2 bg-card/90 hover:bg-card rounded-lg border shadow-lg transition-colors"
            title="닫기 (ESC)"
          >
            <XMarkIcon className="w-6 h-6 text-foreground" />
          </button>

          {/* Fullscreen Graph */}
          <div className="w-full h-full">
            <GraphView
              nodes={response.graph?.nodes || []}
              edges={response.graph?.edges || []}
              isFullscreen={true}
              onToggleFullscreen={() => setIsFullscreen(false)}
            />
          </div>
        </div>
      )}
    </div>
  );
}

function TableView({ rows }: { rows: Record<string, unknown>[] }) {
  if (rows.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center py-12 text-muted-foreground">
        <TableCellsIcon className="w-12 h-12 mb-3 opacity-20" />
        <p>표시할 데이터가 없습니다.</p>
      </div>
    );
  }

  const columns = Array.from(new Set(rows.flatMap((row) => Object.keys(row))));

  return (
    <div className="w-full overflow-auto">
      <table className="w-full text-sm text-left">
        <thead className="text-xs text-muted-foreground uppercase bg-muted/50 sticky top-0 z-10">
          <tr>
            {columns.map((col) => (
              <th key={col} className="px-6 py-3 font-medium whitespace-nowrap">
                {col}
              </th>
            ))}
          </tr>
        </thead>
        <tbody className="divide-y divide-border">
          {rows.map((row, idx) => (
            <tr key={idx} className="bg-card hover:bg-muted/30 transition-colors">
              {columns.map((col) => (
                <td key={col} className="px-6 py-3 whitespace-nowrap text-foreground">
                  {formatCellValue(row[col])}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function formatCellValue(value: unknown): string {
  if (value === null || value === undefined) return '-';
  if (typeof value === 'object') {
    if ('_type' in (value as any) && (value as any)._type === 'node') {
      const node = value as any;
      return node.name || node.emp_id || node.id || 'Node';
    }
    return JSON.stringify(value);
  }
  return String(value);
}

function RawView({ rows }: { rows: Record<string, unknown>[] }) {
  return (
    <pre className="p-4 text-xs font-mono bg-zinc-950 text-zinc-50 min-h-full">
      {JSON.stringify(rows, null, 2)}
    </pre>
  );
}

function CypherView({ cypher, params }: { cypher: string; params: Record<string, unknown> }) {
  const [copied, setCopy] = useState(false);

  const handleCopy = () => {
    navigator.clipboard.writeText(cypher);
    setCopy(true);
    setTimeout(() => setCopy(false), 2000);
  };

  return (
    <div className="p-0">
      <div className="relative group">
        <pre className="p-6 text-sm font-mono bg-zinc-950 text-zinc-100 overflow-auto leading-relaxed">
          <code>{cypher}</code>
        </pre>
        <button
          onClick={handleCopy}
          className="absolute top-4 right-4 px-3 py-1.5 text-xs font-medium bg-white/10 hover:bg-white/20 text-white rounded-md transition-colors opacity-0 group-hover:opacity-100"
        >
          {copied ? '복사됨!' : '쿼리 복사'}
        </button>
      </div>
      
      {Object.keys(params).length > 0 && (
        <div className="border-t">
          <div className="px-4 py-2 bg-muted/30 text-xs font-medium text-muted-foreground border-b">
            Parameters
          </div>
          <pre className="p-4 text-xs font-mono bg-muted/10 text-muted-foreground overflow-auto">
            {JSON.stringify(params, null, 2)}
          </pre>
        </div>
      )}
    </div>
  );
}

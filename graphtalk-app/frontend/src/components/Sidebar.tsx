'use client';

import { useState } from 'react';
import { useSchemaStore, useChatStore, useGraphStore, useUIStore } from '@/lib/store';
import { getSchemaGraph } from '@/lib/api';
import {
  MagnifyingGlassIcon,
  CircleStackIcon,
  ArrowsRightLeftIcon,
  ChevronDownIcon,
  ChevronRightIcon,
  LightBulbIcon,
  ShareIcon,
  CubeTransparentIcon,
} from '@heroicons/react/24/outline';
import { cn } from '@/lib/utils';
import HelpTooltip from './HelpTooltip';

export default function Sidebar() {
  const { schema, isLoading, error } = useSchemaStore();
  const { addMessage } = useChatStore();
  const { setGraph } = useGraphStore();
  const { setActiveTab } = useUIStore();
  const [searchQuery, setSearchQuery] = useState('');
  const [expandedLabels, setExpandedLabels] = useState<Set<string>>(new Set());
  const [expandedRels, setExpandedRels] = useState<Set<string>>(new Set());
  const [showNodeLabels, setShowNodeLabels] = useState(true);
  const [showRelationships, setShowRelationships] = useState(true);
  const [showExamples, setShowExamples] = useState(true);
  const [isLoadingGraph, setIsLoadingGraph] = useState(false);

  const handleShowSchemaGraph = async () => {
    setIsLoadingGraph(true);
    try {
      const result = await getSchemaGraph();

      addMessage({
        id: `user-schema-${Date.now()}`,
        role: 'user',
        content: '온톨로지 스키마 구조 보기',
        timestamp: new Date(),
      });

      addMessage({
        id: `assistant-schema-${Date.now()}`,
        role: 'assistant',
        content: '',
        timestamp: new Date(),
        response: {
          interpretation_ko: '온톨로지 스키마의 노드 타입과 관계 구조를 시각화합니다.',
          cypher: `// Schema Overview\n// Nodes: ${result.stats.nodeTypes.length}\n// Relationships: ${result.stats.edgeTypes.length}`,
          params: {},
          rows: result.stats.edgeTypes.map(type => ({ relationType: type })),
          graph: result.graph,
          why: [
            `Nodes: ${result.stats.nodeTypes.join(', ')}`,
            `Edges: ${result.stats.edgeTypes.join(', ')}`,
          ],
        },
      });

      setGraph(result.graph.nodes, result.graph.edges);
      setActiveTab('graph');
    } catch (err) {
      console.error('Failed to load schema graph:', err);
    } finally {
      setIsLoadingGraph(false);
    }
  };

  const toggleSet = (set: Set<string>, val: string, setter: (s: Set<string>) => void) => {
    const newSet = new Set(set);
    if (newSet.has(val)) {
      newSet.delete(val);
    } else {
      newSet.add(val);
    }
    setter(newSet);
  };

  if (isLoading) {
    return (
      <div className="p-6 space-y-6">
        <div className="space-y-3">
          <div className="h-4 bg-muted rounded w-1/3 animate-pulse" />
          <div className="h-10 bg-muted rounded-lg animate-pulse" />
        </div>
        <div className="space-y-4">
          {[1, 2, 3].map((i) => (
            <div key={i} className="space-y-2">
              <div className="h-4 bg-muted rounded w-3/4 animate-pulse" />
              <div className="h-20 bg-muted rounded-lg animate-pulse opacity-50" />
            </div>
          ))}
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="p-6 flex flex-col items-center justify-center h-full text-center">
        <div className="w-12 h-12 bg-red-100 dark:bg-red-900/20 rounded-full flex items-center justify-center mb-3">
          <CubeTransparentIcon className="w-6 h-6 text-red-600 dark:text-red-400" />
        </div>
        <p className="text-sm font-medium text-foreground">스키마 로드 실패</p>
        <p className="text-xs text-muted-foreground mt-1">{error}</p>
      </div>
    );
  }

  if (!schema) return null;

  const filteredLabels = Object.entries(schema.labels).filter(([name]) =>
    name.toLowerCase().includes(searchQuery.toLowerCase())
  );

  const filteredRels = Object.entries(schema.relationships).filter(([name]) =>
    name.toLowerCase().includes(searchQuery.toLowerCase())
  );

  return (
    <div className="h-full flex flex-col bg-card">
      {/* Header */}
      <div className="p-4 border-b space-y-4">
        <div className="flex items-center justify-between">
          <h2 className="font-semibold text-foreground flex items-center gap-2">
            <CubeTransparentIcon className="w-5 h-5 text-primary" />
            Schema Explorer
            <HelpTooltip
              title="Schema Explorer"
              content={
                <div className="space-y-2">
                  <p>지식 그래프의 스키마(구조)를 탐색합니다.</p>
                  <p><strong>Node Labels:</strong> 데이터 유형 (직원, 스킬, 프로젝트 등)</p>
                  <p><strong>Relationships:</strong> 노드 간 연결 관계</p>
                  <p><strong>Example Queries:</strong> 클릭하여 복사 후 사용</p>
                </div>
              }
            />
          </h2>
          <button
            onClick={handleShowSchemaGraph}
            disabled={isLoadingGraph}
            className="text-xs flex items-center gap-1.5 px-2.5 py-1.5 bg-primary/10 text-primary hover:bg-primary/20 rounded-md transition-colors disabled:opacity-50 font-medium"
          >
            {isLoadingGraph ? (
              <div className="w-3 h-3 border-2 border-primary border-t-transparent rounded-full animate-spin" />
            ) : (
              <ShareIcon className="w-3.5 h-3.5" />
            )}
            Visualize
          </button>
        </div>
        
        <div className="relative">
          <MagnifyingGlassIcon className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
          <input
            type="text"
            placeholder="Search schema..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="w-full pl-9 pr-4 py-2 text-sm bg-muted/50 border-transparent focus:bg-background border focus:border-primary/50 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary/20 transition-all placeholder:text-muted-foreground"
          />
        </div>
      </div>

      {/* Content */}
      <div className="flex-1 overflow-y-auto p-2 scroll-smooth">
        <div className="space-y-1">
          {/* Node Labels */}
          <div className="px-2 py-3">
            <button
              onClick={() => setShowNodeLabels(!showNodeLabels)}
              className="w-full flex items-center justify-between text-xs font-semibold text-muted-foreground uppercase tracking-wider mb-2 group"
            >
              <span className="flex items-center gap-2">
                <CircleStackIcon className="w-3.5 h-3.5 group-hover:text-blue-500 transition-colors" />
                Node Labels
                <span className="bg-muted text-muted-foreground px-1.5 py-0.5 rounded-full text-[10px]">
                  {filteredLabels.length}
                </span>
              </span>
              {showNodeLabels ? (
                <ChevronDownIcon className="w-3.5 h-3.5" />
              ) : (
                <ChevronRightIcon className="w-3.5 h-3.5" />
              )}
            </button>
            {showNodeLabels && <div className="space-y-1">
              {filteredLabels.map(([name, info]) => (
                <div key={name} className="border border-border/50 rounded-lg bg-card overflow-hidden">
                  <button
                    onClick={() => toggleSet(expandedLabels, name, setExpandedLabels)}
                    className={cn(
                      "w-full flex items-center justify-between px-3 py-2 text-sm hover:bg-muted/50 transition-colors",
                      expandedLabels.has(name) ? "bg-muted/30" : ""
                    )}
                  >
                    <div className="flex items-center gap-2">
                      <div className="w-2 h-2 rounded-full bg-blue-500" />
                      <span className="font-medium text-foreground">{name}</span>
                    </div>
                    {expandedLabels.has(name) ? (
                      <ChevronDownIcon className="w-3.5 h-3.5 text-muted-foreground" />
                    ) : (
                      <ChevronRightIcon className="w-3.5 h-3.5 text-muted-foreground" />
                    )}
                  </button>
                  
                  {expandedLabels.has(name) && (
                    <div className="px-3 py-2 border-t border-border/50 bg-muted/10 space-y-2">
                      <p className="text-xs text-muted-foreground">{info.description}</p>
                      <div className="space-y-1">
                        {info.properties.map((prop) => (
                          <div key={prop.name} className="flex items-center justify-between text-xs p-1.5 bg-background rounded border border-border/50">
                            <span className="font-medium text-foreground">{prop.name}</span>
                            <span className="text-muted-foreground bg-muted px-1.5 py-0.5 rounded">{prop.type}</span>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              ))}
            </div>}
          </div>

          {/* Relationships */}
          <div className="px-2 py-3">
            <button
              onClick={() => setShowRelationships(!showRelationships)}
              className="w-full flex items-center justify-between text-xs font-semibold text-muted-foreground uppercase tracking-wider mb-2 group"
            >
              <span className="flex items-center gap-2">
                <ArrowsRightLeftIcon className="w-3.5 h-3.5 group-hover:text-orange-500 transition-colors" />
                Relationships
                <span className="bg-muted text-muted-foreground px-1.5 py-0.5 rounded-full text-[10px]">
                  {filteredRels.length}
                </span>
              </span>
              {showRelationships ? (
                <ChevronDownIcon className="w-3.5 h-3.5" />
              ) : (
                <ChevronRightIcon className="w-3.5 h-3.5" />
              )}
            </button>
            {showRelationships && <div className="space-y-1">
              {filteredRels.map(([name, info]) => (
                <div key={name} className="border border-border/50 rounded-lg bg-card overflow-hidden">
                  <button
                    onClick={() => toggleSet(expandedRels, name, setExpandedRels)}
                    className={cn(
                      "w-full flex items-center justify-between px-3 py-2 text-sm hover:bg-muted/50 transition-colors",
                      expandedRels.has(name) ? "bg-muted/30" : ""
                    )}
                  >
                    <div className="flex items-center gap-2">
                      <div className="w-2 h-2 rounded-full bg-orange-500" />
                      <span className="font-medium text-foreground">{name}</span>
                    </div>
                    {expandedRels.has(name) ? (
                      <ChevronDownIcon className="w-3.5 h-3.5 text-muted-foreground" />
                    ) : (
                      <ChevronRightIcon className="w-3.5 h-3.5 text-muted-foreground" />
                    )}
                  </button>
                  
                  {expandedRels.has(name) && (
                    <div className="px-3 py-2 border-t border-border/50 bg-muted/10 space-y-2">
                      <div className="flex items-center gap-2 text-xs text-muted-foreground bg-background p-2 rounded border border-border/50 justify-center">
                        <span className="font-medium text-foreground">{info.source}</span>
                        <ArrowsRightLeftIcon className="w-3 h-3" />
                        <span className="font-medium text-foreground">{info.target}</span>
                      </div>
                      <p className="text-xs text-muted-foreground">{info.description}</p>
                    </div>
                  )}
                </div>
              ))}
            </div>}
          </div>

          {/* Examples */}
          <div className="px-2 py-3">
            <button
              onClick={() => setShowExamples(!showExamples)}
              className="w-full flex items-center justify-between text-xs font-semibold text-muted-foreground uppercase tracking-wider mb-2 group"
            >
              <span className="flex items-center gap-2">
                <LightBulbIcon className="w-3.5 h-3.5 group-hover:text-yellow-500 transition-colors" />
                Example Queries
              </span>
              {showExamples ? (
                <ChevronDownIcon className="w-3.5 h-3.5" />
              ) : (
                <ChevronRightIcon className="w-3.5 h-3.5" />
              )}
            </button>
            
            {showExamples && (
              <div className="space-y-2">
                {schema.examples.slice(0, 5).map((example, idx) => (
                  <button
                    key={idx}
                    onClick={() => navigator.clipboard.writeText(example.question_ko)}
                    className="w-full text-left text-xs p-3 bg-yellow-50/50 dark:bg-yellow-900/10 border border-yellow-200/50 dark:border-yellow-800/30 rounded-lg hover:bg-yellow-100/50 dark:hover:bg-yellow-900/20 text-foreground transition-all group relative"
                  >
                    {example.question_ko}
                    <div className="absolute right-2 top-1/2 -translate-y-1/2 opacity-0 group-hover:opacity-100 text-[10px] font-medium text-yellow-600 dark:text-yellow-500">
                      Copy
                    </div>
                  </button>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
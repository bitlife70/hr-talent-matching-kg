'use client';

import { useCallback, useRef, useEffect, useState, useMemo } from 'react';
import dynamic from 'next/dynamic';
import type { GraphNode, GraphEdge } from '@/types';
import { useGraphStore } from '@/lib/store';
import { expandNode } from '@/lib/api';
import {
  ArrowsPointingOutIcon,
  ArrowsPointingInIcon,
  MagnifyingGlassPlusIcon,
  MagnifyingGlassMinusIcon,
  ArrowPathIcon,
  XMarkIcon,
} from '@heroicons/react/24/outline';
import { cn } from '@/lib/utils';

const HelpTooltip = dynamic(() => import('./HelpTooltip'), { ssr: false });

// Dynamically import ForceGraph2D to avoid SSR issues
const ForceGraph2D = dynamic(() => import('react-force-graph-2d'), {
  ssr: false,
  loading: () => (
    <div className="flex items-center justify-center h-full bg-muted/5">
      <div className="flex flex-col items-center gap-2">
        <div className="animate-spin w-8 h-8 border-4 border-primary border-t-transparent rounded-full" />
        <span className="text-sm text-muted-foreground">그래프 엔진 로딩 중...</span>
      </div>
    </div>
  ),
});

// Semantic Colors using CSS variables concept (hex values for canvas)
const NODE_COLORS: Record<string, string> = {
  Employee: '#3b82f6',    // primary-500
  Skill: '#10b981',       // emerald-500
  Project: '#f59e0b',     // amber-500
  JobRole: '#8b5cf6',     // violet-500
  Domain: '#ef4444',      // red-500
  OrgUnit: '#6366f1',     // indigo-500
  Availability: '#14b8a6', // teal-500
  default: '#6b7280',     // gray-500
};

interface GraphViewProps {
  nodes: GraphNode[];
  edges: GraphEdge[];
  height?: number;
  isFullscreen?: boolean;
  onToggleFullscreen?: () => void;
}

interface ForceGraphNode extends GraphNode {
  x?: number;
  y?: number;
  vx?: number;
  vy?: number;
  fx?: number | null;
  fy?: number | null;
}

interface ForceGraphLink {
  source: string | ForceGraphNode;
  target: string | ForceGraphNode;
  type: string;
  properties: Record<string, unknown>;
}

export default function GraphView({ nodes, edges, height, isFullscreen, onToggleFullscreen }: GraphViewProps) {
  const graphRef = useRef<any>(null);
  const containerRef = useRef<HTMLDivElement>(null);
  const hoveredNodeRef = useRef<ForceGraphNode | null>(null);
  const selectNode = useGraphStore((state) => state.selectNode);
  const addToGraph = useGraphStore((state) => state.addToGraph);
  const [hoveredNode, setHoveredNode] = useState<ForceGraphNode | null>(null);
  const [isExpanding, setIsExpanding] = useState(false);
  const [dimensions, setDimensions] = useState({ width: 0, height: 0 });

  // Configure force simulation for better layout
  useEffect(() => {
    if (graphRef.current) {
      // Increase charge strength (repulsion) so nodes spread out more
      graphRef.current.d3Force('charge')?.strength(-300);
      // Increase link distance so edges are more visible
      graphRef.current.d3Force('link')?.distance(100);
      // Add collision detection to prevent node overlap
      graphRef.current.d3Force('collision', null);
    }
  }, [graphRef.current, nodes, edges]);

  hoveredNodeRef.current = hoveredNode;

  // Responsive dimensions
  useEffect(() => {
    if (!containerRef.current) return;

    const resizeObserver = new ResizeObserver((entries) => {
      for (const entry of entries) {
        setDimensions({
          width: entry.contentRect.width,
          height: entry.contentRect.height,
        });
      }
    });

    resizeObserver.observe(containerRef.current);
    return () => resizeObserver.disconnect();
  }, []);

  const graphData = useMemo(() => ({
    nodes: nodes.map((node) => ({ ...node })),
    links: edges.map((edge) => ({
      source: edge.source,
      target: edge.target,
      type: edge.type,
      properties: edge.properties,
    })),
  }), [nodes, edges]);

  const handleNodeClick = useCallback(
    (node: any) => {
      const forceNode = node as ForceGraphNode;
      selectNode({
        id: forceNode.id,
        label: forceNode.label,
        properties: forceNode.properties,
      });

      // Center on node without changing zoom level
      if (graphRef.current) {
        graphRef.current.centerAt(forceNode.x, forceNode.y, 500);
      }
    },
    [selectNode]
  );

  const handleNodeRightClick = useCallback(
    async (node: any, event: any) => {
      const forceNode = node as ForceGraphNode;
      if (isExpanding) return;

      setIsExpanding(true);
      try {
        const result = await expandNode(forceNode.id, 1, 20);
        if (!result.error && result.graph) {
          addToGraph(result.graph.nodes, result.graph.edges);
        }
      } catch (error) {
        console.error('Failed to expand node:', error);
      } finally {
        setIsExpanding(false);
      }
    },
    [addToGraph, isExpanding]
  );

  const handleZoomIn = () => {
    if (graphRef.current) {
      const currentZoom = graphRef.current.zoom();
      graphRef.current.zoom(currentZoom * 1.5, 300);
    }
  };

  const handleZoomOut = () => {
    if (graphRef.current) {
      const currentZoom = graphRef.current.zoom();
      graphRef.current.zoom(currentZoom / 1.5, 300);
    }
  };

  const handleReset = () => {
    if (graphRef.current) {
      graphRef.current.zoomToFit(400, 50);
    }
  };

  const getNodeColor = useCallback((node: any) => {
    const forceNode = node as ForceGraphNode;
    return NODE_COLORS[forceNode.label] || NODE_COLORS.default;
  }, []);

  const nodeCanvasObject = useCallback((node: any, ctx: CanvasRenderingContext2D, globalScale: number) => {
    const forceNode = node as ForceGraphNode;
    const props = forceNode.properties;
    const label = (props.name || props.skill_name || props.emp_id || props.project_id || forceNode.label) as string;
    const fontSize = 12 / globalScale;
    const nodeSize = 6;
    const isHovered = hoveredNodeRef.current?.id === forceNode.id;

    // Draw node shadow
    if (isHovered) {
      ctx.beginPath();
      ctx.arc(forceNode.x!, forceNode.y!, nodeSize + 4, 0, 2 * Math.PI);
      ctx.fillStyle = 'rgba(255, 255, 255, 0.2)';
      ctx.fill();
    }

    // Draw node circle
    ctx.beginPath();
    ctx.arc(forceNode.x!, forceNode.y!, nodeSize, 0, 2 * Math.PI);
    ctx.fillStyle = getNodeColor(forceNode);
    ctx.fill();

    // Draw border
    if (isHovered) {
      ctx.strokeStyle = '#fff';
      ctx.lineWidth = 2 / globalScale;
      ctx.stroke();
    }

    // Draw label
    if (globalScale >= 1.5 || isHovered) {
      ctx.font = `${fontSize}px Sans-Serif`;
      ctx.textAlign = 'center';
      ctx.textBaseline = 'top';
      
      // Text background for readability
      const textWidth = ctx.measureText(label).width;
      const bckgDimensions = [textWidth, fontSize].map(n => n + fontSize * 0.2);
      ctx.fillStyle = 'rgba(0, 0, 0, 0.6)';
      ctx.fillRect(
        forceNode.x! - bckgDimensions[0] / 2, 
        forceNode.y! + nodeSize + 2, 
        bckgDimensions[0], 
        bckgDimensions[1]
      );

      ctx.fillStyle = '#fff';
      ctx.fillText(label, forceNode.x!, forceNode.y! + nodeSize + 2);
    }
  }, [getNodeColor]);

  if (nodes.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center h-full min-h-[300px] text-muted-foreground bg-muted/10 rounded-lg border border-dashed m-2">
        <div className="p-4 rounded-full bg-background mb-3 shadow-sm">
          <ArrowsPointingOutIcon className="w-6 h-6 text-muted-foreground" />
        </div>
        <p className="font-medium">시각화할 데이터가 없습니다</p>
        <p className="text-sm mt-1">대화창에 질문을 입력하여 데이터를 탐색해보세요.</p>
      </div>
    );
  }

  return (
    <div ref={containerRef} className="relative w-full h-full min-h-[400px] bg-slate-950 overflow-hidden graph-container">
      {/* Controls */}
      <div className="absolute top-4 right-4 z-10 flex flex-col gap-2">
        <div className="bg-card/90 backdrop-blur shadow-sm border rounded-lg p-1 flex flex-col gap-1">
          <button
            onClick={handleZoomIn}
            className="p-2 hover:bg-accent rounded-md transition-colors"
            title="확대"
          >
            <MagnifyingGlassPlusIcon className="w-4 h-4 text-foreground" />
          </button>
          <button
            onClick={handleZoomOut}
            className="p-2 hover:bg-accent rounded-md transition-colors"
            title="축소"
          >
            <MagnifyingGlassMinusIcon className="w-4 h-4 text-foreground" />
          </button>
          <div className="h-px bg-border my-0.5" />
          <button
            onClick={handleReset}
            className="p-2 hover:bg-accent rounded-md transition-colors"
            title="화면 맞춤"
          >
            <ArrowPathIcon className="w-4 h-4 text-foreground" />
          </button>
          {onToggleFullscreen && (
            <>
              <div className="h-px bg-border my-0.5" />
              <button
                onClick={onToggleFullscreen}
                className="p-2 hover:bg-accent rounded-md transition-colors"
                title={isFullscreen ? "축소" : "전체 화면"}
              >
                {isFullscreen ? (
                  <ArrowsPointingInIcon className="w-4 h-4 text-foreground" />
                ) : (
                  <ArrowsPointingOutIcon className="w-4 h-4 text-foreground" />
                )}
              </button>
            </>
          )}
        </div>
      </div>

      {/* Legend */}
      <div className="absolute top-4 left-4 z-10">
        <div className="bg-card/90 backdrop-blur shadow-sm border rounded-lg p-3">
          <div className="text-xs font-semibold text-muted-foreground mb-2 uppercase tracking-wider flex items-center gap-1">
            Node Types
            <HelpTooltip
              title="그래프 사용법"
              position="right"
              content={
                <div className="space-y-2">
                  <p><strong>노드 클릭:</strong> 상세 정보 보기</p>
                  <p><strong>노드 우클릭:</strong> 연결된 노드 확장</p>
                  <p><strong>드래그:</strong> 그래프 이동</p>
                  <p><strong>휠 스크롤:</strong> 확대/축소</p>
                  <p><strong>노드 드래그:</strong> 위치 고정</p>
                </div>
              }
            />
          </div>
          <div className="grid grid-cols-2 gap-x-4 gap-y-1.5">
            {Object.entries(NODE_COLORS)
              .filter(([key]) => key !== 'default')
              .map(([label, color]) => (
                <div key={label} className="flex items-center gap-2">
                  <span
                    className="w-2.5 h-2.5 rounded-full shadow-sm ring-1 ring-white/10"
                    style={{ backgroundColor: color }}
                  />
                  <span className="text-xs text-foreground font-medium">{label}</span>
                </div>
              ))}
          </div>
        </div>
      </div>

      {/* Tooltip */}
      {hoveredNode && (
        <div className="absolute bottom-4 left-4 z-10 max-w-xs animate-in fade-in slide-in-from-bottom-2 duration-200">
          <div className="bg-card/95 backdrop-blur border rounded-xl shadow-lg overflow-hidden">
            <div className="px-4 py-3 border-b bg-muted/30 flex items-center gap-3">
              <div
                className="w-3 h-3 rounded-full ring-2 ring-white/20"
                style={{ backgroundColor: getNodeColor(hoveredNode) }}
              />
              <div>
                <div className="font-semibold text-sm">{hoveredNode.label}</div>
                <div className="text-xs text-muted-foreground">ID: {hoveredNode.id}</div>
              </div>
            </div>
            <div className="p-3 space-y-1.5">
              {Object.entries(hoveredNode.properties).slice(0, 5).map(([key, value]) => (
                <div key={key} className="text-xs flex justify-between gap-4">
                  <span className="text-muted-foreground font-medium">{key}</span>
                  <span className="text-foreground text-right truncate max-w-[150px]" title={String(value)}>
                    {String(value)}
                  </span>
                </div>
              ))}
            </div>
            <div className="bg-primary/5 px-3 py-1.5 text-[10px] text-primary text-center font-medium border-t border-primary/10">
              우클릭하여 연결된 노드 확장
            </div>
          </div>
        </div>
      )}

      {/* Expanding Loader */}
      {isExpanding && (
        <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 z-50">
          <div className="bg-background/80 backdrop-blur rounded-full px-4 py-2 shadow-xl border flex items-center gap-2">
            <div className="w-4 h-4 border-2 border-primary border-t-transparent rounded-full animate-spin" />
            <span className="text-sm font-medium">데이터 불러오는 중...</span>
          </div>
        </div>
      )}

      {dimensions.width > 0 && dimensions.height > 0 && (
        <ForceGraph2D
          ref={graphRef}
          width={dimensions.width}
          height={dimensions.height}
          graphData={graphData}
          nodeId="id"
          backgroundColor="#020617" // slate-950
          nodeLabel={() => ''} // Disable default tooltip
          nodeColor={getNodeColor}
          nodeRelSize={6}
          nodeCanvasObject={nodeCanvasObject}
          linkColor={(link: any) => '#64748b'} // slate-500 (brighter for visibility)
          linkWidth={2}
          linkCurvature={0.2} // Curve links so they don't hide behind nodes
          linkDirectionalArrowLength={4}
          linkDirectionalArrowRelPos={0.9}
          linkDirectionalParticles={0}
          onNodeClick={handleNodeClick}
          onNodeRightClick={handleNodeRightClick}
          onNodeHover={(node) => {
            hoveredNodeRef.current = (node as ForceGraphNode) || null;
            setHoveredNode((node as ForceGraphNode) || null);
          }}
          cooldownTicks={150}
          d3AlphaDecay={0.015}
          d3VelocityDecay={0.25}
          warmupTicks={50}
        />
      )}
    </div>
  );
}

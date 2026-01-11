'use client';

import { useState, useRef, useEffect } from 'react';
import ReactMarkdown from 'react-markdown';
import { useChatStore, useUIStore, useGraphStore } from '@/lib/store';
import { sendChatMessage } from '@/lib/api';
import type { ChatMessage } from '@/types';
import { PaperAirplaneIcon, UserIcon, SparklesIcon } from '@heroicons/react/24/solid';
import ResultTabs from './ResultTabs';
import { cn } from '@/lib/utils';
import HelpTooltip from './HelpTooltip';

function generateId(): string {
  return Math.random().toString(36).substring(2, 15);
}

export default function ChatPanel() {
  const { messages, isLoading, addMessage, setLoading } = useChatStore();
  const { setGraph } = useGraphStore();
  const { setActiveTab } = useUIStore();
  const [input, setInput] = useState('');
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLTextAreaElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim() || isLoading) return;

    const userMessage: ChatMessage = {
      id: generateId(),
      role: 'user',
      content: input.trim(),
      timestamp: new Date(),
    };

    addMessage(userMessage);
    setInput('');
    setLoading(true);

    try {
      const response = await sendChatMessage({
        message: userMessage.content,
        topK: 50,
      });

      const assistantMessage: ChatMessage = {
        id: generateId(),
        role: 'assistant',
        content: response.interpretation_ko,
        timestamp: new Date(),
        response,
      };

      addMessage(assistantMessage);

      if (response.graph && response.graph.nodes.length > 0) {
        setGraph(response.graph.nodes, response.graph.edges);
        setActiveTab('graph');
      } else if (response.rows.length > 0) {
        setActiveTab('table');
      }
    } catch (error) {
      const errorMessage: ChatMessage = {
        id: generateId(),
        role: 'assistant',
        content: '오류가 발생했습니다.',
        timestamp: new Date(),
        response: {
          interpretation_ko: '오류가 발생했습니다.',
          cypher: '',
          params: {},
          rows: [],
          graph: { nodes: [], edges: [] },
          why: [],
          error: error instanceof Error ? error.message : 'Unknown error',
        },
      };
      addMessage(errorMessage);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit(e);
    }
  };

  return (
    <div className="h-full flex flex-col bg-muted/10 relative">
      {/* Messages Area */}
      <div className="flex-1 overflow-y-auto p-4 space-y-6 scroll-smooth">
        {messages.length === 0 && <WelcomeScreen setInput={setInput} />}

        {messages.map((message) => (
          <MessageBubble key={message.id} message={message} />
        ))}

        {isLoading && (
          <div className="flex items-center gap-3 p-4 max-w-3xl mx-auto w-full">
            <div className="w-8 h-8 rounded-full bg-primary/10 flex items-center justify-center shrink-0">
              <SparklesIcon className="w-5 h-5 text-primary animate-pulse" />
            </div>
            <div className="flex gap-1">
              <div className="w-2 h-2 bg-primary/40 rounded-full animate-bounce [animation-delay:-0.3s]" />
              <div className="w-2 h-2 bg-primary/40 rounded-full animate-bounce [animation-delay:-0.15s]" />
              <div className="w-2 h-2 bg-primary/40 rounded-full animate-bounce" />
            </div>
          </div>
        )}

        <div ref={messagesEndRef} className="h-4" />
      </div>

      {/* Input Area */}
      <div className="p-4 bg-background border-t">
        <div className="max-w-3xl mx-auto relative">
          <form onSubmit={handleSubmit} className="relative flex items-end gap-2 bg-muted/30 p-2 rounded-xl border focus-within:ring-2 focus-within:ring-primary/20 focus-within:border-primary transition-all">
            <textarea
              ref={inputRef}
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder="질문을 입력하세요..."
              className="flex-1 max-h-[200px] min-h-[44px] w-full resize-none bg-transparent border-none focus:ring-0 px-3 py-2.5 text-sm placeholder:text-muted-foreground"
              rows={1}
              style={{ height: 'auto', overflow: 'hidden' }} 
              onInput={(e) => {
                const target = e.target as HTMLTextAreaElement;
                target.style.height = 'auto';
                target.style.height = `${Math.min(target.scrollHeight, 200)}px`;
              }}
            />
            <button
              type="submit"
              disabled={isLoading || !input.trim()}
              className="p-2 bg-primary text-primary-foreground rounded-lg hover:bg-primary/90 disabled:opacity-50 disabled:cursor-not-allowed transition-all shrink-0 mb-0.5 mr-0.5"
            >
              <PaperAirplaneIcon className="w-5 h-5" />
            </button>
          </form>
          <div className="text-center mt-2">
            <p className="text-[10px] text-muted-foreground">
              GraphTalk는 실수를 할 수 있습니다. 중요한 정보는 확인이 필요합니다.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}

function WelcomeScreen({ setInput }: { setInput: (s: string) => void }) {
  return (
    <div className="h-full flex flex-col items-center justify-center p-8 text-center space-y-8 animate-in fade-in slide-in-from-bottom-4 duration-500">
      <div className="space-y-2">
        <div className="w-16 h-16 bg-primary/10 rounded-2xl flex items-center justify-center mx-auto mb-6">
          <SparklesIcon className="w-8 h-8 text-primary" />
        </div>
        <div className="flex items-center justify-center gap-2">
          <h2 className="text-2xl font-bold tracking-tight">무엇을 도와드릴까요?</h2>
          <HelpTooltip
            title="자연어 질의"
            content={
              <div className="space-y-2">
                <p>한국어로 자유롭게 질문하세요.</p>
                <p><strong>예시:</strong></p>
                <ul className="list-disc list-inside text-xs space-y-1">
                  <li>Python 스킬 가진 사람 보여줘</li>
                  <li>PM 역할 직원 중 가용한 사람</li>
                  <li>홍길동과 같은 프로젝트 한 사람</li>
                </ul>
                <p className="text-xs mt-2">질문이 Cypher 쿼리로 자동 변환됩니다.</p>
              </div>
            }
          />
        </div>
        <p className="text-muted-foreground">HR 데이터에 대한 인사이트를 자연어로 질문하세요.</p>
      </div>
      
      <div className="grid gap-2 w-full max-w-md">
        {[
          'Python 스킬 레벨 4 이상인 직원 찾아줘',
          '서울 근무하는 PM 역할 직원 보여줘',
          '모든 스킬 목록과 보유 직원 수 알려줘'
        ].map((query, i) => (
          <button
            key={i}
            onClick={() => setInput(query)}
            className="text-sm p-3 rounded-lg border bg-card hover:bg-accent hover:text-accent-foreground text-left transition-colors flex items-center justify-between group"
          >
            <span>{query}</span>
            <PaperAirplaneIcon className="w-4 h-4 opacity-0 group-hover:opacity-100 transition-opacity -rotate-45" />
          </button>
        ))}
      </div>
    </div>
  );
}

function MessageBubble({ message }: { message: ChatMessage }) {
  const isUser = message.role === 'user';

  return (
    <div className={cn("flex w-full max-w-3xl mx-auto gap-4 px-4", isUser ? "flex-row-reverse" : "")}>
      {/* Avatar */}
      <div className={cn(
        "w-8 h-8 rounded-full flex items-center justify-center shrink-0 border",
        isUser ? "bg-muted" : "bg-primary/10 border-primary/20"
      )}>
        {isUser ? (
          <UserIcon className="w-5 h-5 text-muted-foreground" />
        ) : (
          <SparklesIcon className="w-5 h-5 text-primary" />
        )}
      </div>

      {/* Content */}
      <div className={cn("flex flex-col gap-2 min-w-0 max-w-[85%]", isUser ? "items-end" : "items-start")}>
        <div className={cn(
          "px-4 py-3 rounded-2xl text-sm shadow-sm",
          isUser 
            ? "bg-primary text-primary-foreground rounded-tr-sm" 
            : "bg-card border rounded-tl-sm"
        )}>
          {isUser ? (
            <p className="whitespace-pre-wrap leading-relaxed">{message.content}</p>
          ) : (
            <AssistantMessageContent message={message} />
          )}
        </div>
      </div>
    </div>
  );
}

function AssistantMessageContent({ message }: { message: ChatMessage }) {
  const response = message.response;

  if (!response) {
    return <p className="leading-relaxed">{message.content}</p>;
  }

  if (response.error) {
    return (
      <div className="space-y-2">
        <p className="font-medium text-destructive">오류가 발생했습니다.</p>
        <p className="text-muted-foreground">{response.error}</p>
      </div>
    );
  }

  return (
    <div className="space-y-4 w-full">
      <div className="prose prose-sm dark:prose-invert max-w-none">
        <ReactMarkdown>{response.interpretation_ko}</ReactMarkdown>
      </div>

      {response.why && response.why.length > 0 && (
        <div className="flex flex-wrap gap-2 pt-2">
          {response.why.map((reason, i) => (
            <span key={i} className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-accent text-accent-foreground">
              {reason}
            </span>
          ))}
        </div>
      )}

      {/* Result Visualization */}
      <div className="mt-4 w-full">
        <ResultTabs response={response} />
      </div>
    </div>
  );
}
'use client';

import { useEffect, useState } from 'react';
import { useSchemaStore, useUIStore } from '@/lib/store';
import { getSchema } from '@/lib/api';
import Sidebar from '@/components/Sidebar';
import ChatPanel from '@/components/ChatPanel';
import RightPanel from '@/components/RightPanel';
import { SunIcon, MoonIcon, MagnifyingGlassIcon } from '@heroicons/react/24/outline';
import { cn } from '@/lib/utils';

export default function Home() {
  const { setSchema, setLoading, setError } = useSchemaStore();
  const { darkMode, toggleDarkMode, setDarkMode } = useUIStore();
  const [isClient, setIsClient] = useState(false);

  useEffect(() => {
    setIsClient(true);
  }, []);

  useEffect(() => {
    async function loadSchema() {
      setLoading(true);
      try {
        const schema = await getSchema();
        setSchema(schema);
      } catch (error) {
        setError(error instanceof Error ? error.message : 'Failed to load schema');
      } finally {
        setLoading(false);
      }
    }
    loadSchema();
  }, [setSchema, setLoading, setError]);

  useEffect(() => {
    const savedDarkMode = localStorage.getItem('darkMode');
    if (savedDarkMode !== null) {
      setDarkMode(savedDarkMode === 'true');
    } else if (window.matchMedia('(prefers-color-scheme: dark)').matches) {
      setDarkMode(true);
    }
  }, [setDarkMode]);

  useEffect(() => {
    if (darkMode) {
      document.documentElement.classList.add('dark');
    } else {
      document.documentElement.classList.remove('dark');
    }
    localStorage.setItem('darkMode', String(darkMode));
  }, [darkMode]);

  if (!isClient) return null;

  return (
    <div className="flex flex-col h-screen bg-background text-foreground overflow-hidden">
      <header className="h-14 border-b bg-card flex items-center px-4 justify-between shrink-0 z-10">
        <div className="flex items-center gap-3">
          <div className="p-2 rounded-md bg-primary/10">
            <MagnifyingGlassIcon className="w-5 h-5 text-primary" />
          </div>
          <div>
            <h1 className="font-bold text-lg leading-tight">GraphTalk</h1>
            <p className="text-xs text-muted-foreground">HR Insight Explorer</p>
          </div>
        </div>

        <div className="flex items-center gap-2">
          <button
            onClick={toggleDarkMode}
            className={cn(
              "p-2 rounded-full transition-colors hover:bg-muted",
              darkMode ? "text-yellow-400" : "text-slate-600"
            )}
            title={darkMode ? 'Switch to Light Mode' : 'Switch to Dark Mode'}
          >
            {darkMode ? (
              <SunIcon className="w-5 h-5" />
            ) : (
              <MoonIcon className="w-5 h-5" />
            )}
          </button>
        </div>
      </header>

      <div className="flex-1 flex overflow-hidden">
        <div className="w-[300px] min-w-[250px] border-r bg-card shrink-0">
          <Sidebar />
        </div>
        <div className="flex-1 min-w-0">
          <ChatPanel />
        </div>
        <div className="w-[350px] min-w-[300px] border-l bg-card shrink-0">
          <RightPanel />
        </div>
      </div>
    </div>
  );
}

import { useState } from 'react';
import { useMutation } from '@tanstack/react-query';
import { motion, AnimatePresence } from 'framer-motion';
import { Send, Loader2, Sparkles } from 'lucide-react';
import { api } from '../api/client';
import AgentResultCard from '../components/playground/AgentResultCard';
import ErrorState from '../components/ui/ErrorState';
import type { AgentRunResponse } from '../types';

const EXAMPLE_QUERIES = [
  'What is the latest information about AI agents and calculate 15% of 4500?',
  'Calculate the square root of 144 and search for LangChain agent tutorials',
  'Remember that I prefer concise answers with code examples',
];

export default function Playground() {
  const [query, setQuery] = useState('');
  const [useRag, setUseRag] = useState(false);
  const [useMemory, setUseMemory] = useState(true);
  const [sessionId] = useState(() => `session-${Date.now()}`);

  const mutation = useMutation({
    mutationFn: () =>
      api.runAgents({
        query,
        session_id: sessionId,
        frameworks: ['all'],
        use_rag: useRag,
        use_memory: useMemory,
      }),
  });

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (query.trim()) mutation.mutate();
  };

  return (
    <div className="max-w-7xl mx-auto">
      <div className="mb-8">
        <h1 className="text-3xl font-bold mb-2">Agent Playground</h1>
        <p className="text-gray-500 dark:text-gray-400">
          Run the same query across LangChain, LlamaIndex, and Pure SDK agents
        </p>
      </div>

      <form onSubmit={handleSubmit} className="glass-card mb-8">
        <textarea
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Enter your question..."
          rows={3}
          className="input-field resize-none mb-4"
        />

        <div className="flex flex-wrap items-center gap-4 mb-4">
          <label className="flex items-center gap-2 text-sm cursor-pointer">
            <input
              type="checkbox"
              checked={useMemory}
              onChange={(e) => setUseMemory(e.target.checked)}
              className="rounded border-gray-300 text-brand-600 focus:ring-brand-500"
            />
            Use Memory
          </label>
          <label className="flex items-center gap-2 text-sm cursor-pointer">
            <input
              type="checkbox"
              checked={useRag}
              onChange={(e) => setUseRag(e.target.checked)}
              className="rounded border-gray-300 text-brand-600 focus:ring-brand-500"
            />
            Use RAG (Knowledge Base)
          </label>
        </div>

        <div className="flex flex-wrap gap-2 mb-4">
          {EXAMPLE_QUERIES.map((eq) => (
            <button
              key={eq}
              type="button"
              onClick={() => setQuery(eq)}
              className="text-xs px-3 py-1.5 rounded-lg glass hover:bg-white/90 dark:hover:bg-gray-800/90 transition-all"
            >
              <Sparkles className="w-3 h-3 inline mr-1" />
              {eq.slice(0, 50)}...
            </button>
          ))}
        </div>

        <button
          type="submit"
          disabled={!query.trim() || mutation.isPending}
          className="btn-primary"
        >
          {mutation.isPending ? (
            <>
              <Loader2 className="w-5 h-5 animate-spin" />
              Running agents...
            </>
          ) : (
            <>
              <Send className="w-5 h-5" />
              Compare Frameworks
            </>
          )}
        </button>
      </form>

      {mutation.isError && (
        <ErrorState
          message={(mutation.error as Error).message}
          onRetry={() => mutation.mutate()}
        />
      )}

      <AnimatePresence>
        {mutation.data && (
          <ResultsSection data={mutation.data} isLoading={mutation.isPending} />
        )}
      </AnimatePresence>
    </div>
  );
}

function ResultsSection({ data, isLoading }: { data: AgentRunResponse; isLoading: boolean }) {
  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
    >
      <div className="flex items-center justify-between mb-6">
        <h2 className="text-xl font-semibold">Comparison Results</h2>
        <span className="text-sm text-gray-500">
          Run ID: {data.run_id} · Total: {data.total_latency_ms.toFixed(0)}ms
        </span>
      </div>

      {isLoading ? (
        <div className="grid lg:grid-cols-3 gap-6">
          {[0, 1, 2].map((i) => (
            <div key={i} className="glass-card skeleton h-96" />
          ))}
        </div>
      ) : (
        <div className="grid lg:grid-cols-3 gap-6">
          {data.results.map((result, i) => (
            <AgentResultCard key={result.framework} result={result} index={i} />
          ))}
        </div>
      )}
    </motion.div>
  );
}

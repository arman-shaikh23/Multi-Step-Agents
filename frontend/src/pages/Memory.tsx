import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { motion } from 'framer-motion';
import { Brain, Search, Plus, Trash2, MessageSquare } from 'lucide-react';
import { api } from '../api/client';
import { CardSkeleton } from '../components/ui/LoadingSkeleton';
import EmptyState from '../components/ui/EmptyState';
import ErrorState from '../components/ui/ErrorState';

export default function Memory() {
  const [searchQuery, setSearchQuery] = useState('');
  const [newContent, setNewContent] = useState('');
  const [newCategory, setNewCategory] = useState('fact');
  const queryClient = useQueryClient();

  const { data: memories, isLoading, error, refetch } = useQuery({
    queryKey: ['long-term-memory'],
    queryFn: () => api.getLongTermMemory(),
  });

  const searchMutation = useMutation({
    mutationFn: () => api.searchMemory(searchQuery),
  });

  const saveMutation = useMutation({
    mutationFn: () =>
      api.saveMemory({
        session_id: 'default',
        content: newContent,
        category: newCategory,
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['long-term-memory'] });
      setNewContent('');
    },
  });

  const deleteMutation = useMutation({
    mutationFn: (id: number) => api.deleteMemory(id),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['long-term-memory'] }),
  });

  const displayMemories = searchMutation.data ?? memories ?? [];

  return (
    <div className="max-w-5xl mx-auto">
      <div className="mb-8">
        <h1 className="text-3xl font-bold mb-2">Memory Explorer</h1>
        <p className="text-gray-500 dark:text-gray-400">
          Browse and manage long-term agent memory stored in SQLite
        </p>
      </div>

      <div className="grid md:grid-cols-2 gap-6 mb-8">
        <div className="glass-card">
          <h2 className="font-semibold mb-4 flex items-center gap-2">
            <Search className="w-5 h-5 text-brand-500" />
            Search Memory
          </h2>
          <div className="flex gap-2">
            <input
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Search memories..."
              className="input-field flex-1"
            />
            <button
              onClick={() => searchMutation.mutate()}
              disabled={!searchQuery.trim()}
              className="btn-primary"
            >
              Search
            </button>
          </div>
        </div>

        <div className="glass-card">
          <h2 className="font-semibold mb-4 flex items-center gap-2">
            <Plus className="w-5 h-5 text-brand-500" />
            Add Memory
          </h2>
          <textarea
            value={newContent}
            onChange={(e) => setNewContent(e.target.value)}
            placeholder="Enter memory content..."
            rows={2}
            className="input-field resize-none mb-3"
          />
          <div className="flex gap-2">
            <select
              value={newCategory}
              onChange={(e) => setNewCategory(e.target.value)}
              className="input-field flex-1"
            >
              <option value="fact">Fact</option>
              <option value="preference">Preference</option>
              <option value="conversation">Conversation</option>
            </select>
            <button
              onClick={() => saveMutation.mutate()}
              disabled={!newContent.trim() || saveMutation.isPending}
              className="btn-primary"
            >
              Save
            </button>
          </div>
        </div>
      </div>

      {error && <ErrorState message={(error as Error).message} onRetry={() => refetch()} />}

      {isLoading ? (
        <CardSkeleton />
      ) : displayMemories.length === 0 ? (
        <EmptyState
          icon={Brain}
          title="No memories yet"
          description="Memories will appear here when agents save facts and preferences, or when you add them manually."
        />
      ) : (
        <div className="space-y-3">
          {displayMemories.map((memory, i) => (
            <motion.div
              key={memory.id ?? i}
              initial={{ opacity: 0, x: -10 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: i * 0.05 }}
              className="glass-card flex items-start justify-between gap-4"
            >
              <div className="flex-1">
                <div className="flex items-center gap-2 mb-2">
                  <span className="text-xs px-2 py-0.5 rounded-full bg-brand-500/10 text-brand-600 dark:text-brand-400 font-medium">
                    {memory.category}
                  </span>
                  {memory.score !== undefined && (
                    <span className="text-xs text-gray-400">score: {memory.score}</span>
                  )}
                </div>
                <p className="text-sm">{memory.content}</p>
                {memory.created_at && (
                  <p className="text-xs text-gray-400 mt-2">
                    {new Date(memory.created_at).toLocaleString()}
                  </p>
                )}
              </div>
              {memory.id && (
                <button
                  onClick={() => deleteMutation.mutate(memory.id!)}
                  className="p-2 rounded-lg hover:bg-red-500/10 text-gray-400 hover:text-red-500 transition-colors"
                >
                  <Trash2 className="w-4 h-4" />
                </button>
              )}
            </motion.div>
          ))}
        </div>
      )}

      <div className="mt-8 glass-card">
        <h2 className="font-semibold mb-2 flex items-center gap-2">
          <MessageSquare className="w-5 h-5 text-brand-500" />
          Short-Term Memory
        </h2>
        <p className="text-sm text-gray-500">
          Stores the last 20 messages per session in-memory. Visible during agent runs in the playground.
        </p>
      </div>
    </div>
  );
}

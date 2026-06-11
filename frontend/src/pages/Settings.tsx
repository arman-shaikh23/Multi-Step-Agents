import { useState, useEffect } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { Settings as SettingsIcon, Save, Check } from 'lucide-react';
import { api } from '../api/client';
import { CardSkeleton } from '../components/ui/LoadingSkeleton';
import ErrorState from '../components/ui/ErrorState';

export default function Settings() {
  const queryClient = useQueryClient();
  const { data: settings, isLoading, error, refetch } = useQuery({
    queryKey: ['settings'],
    queryFn: () => api.getSettings(),
  });

  const [model, setModel] = useState('');
  const [memoryLimit, setMemoryLimit] = useState(20);
  const [saved, setSaved] = useState(false);

  useEffect(() => {
    if (settings) {
      setModel(settings.default_model);
      setMemoryLimit(settings.short_term_memory_limit);
    }
  }, [settings]);

  const updateMutation = useMutation({
    mutationFn: () =>
      api.updateSettings({
        default_model: model,
        short_term_memory_limit: memoryLimit,
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['settings'] });
      setSaved(true);
      setTimeout(() => setSaved(false), 2000);
    },
  });

  if (isLoading) return <CardSkeleton />;
  if (error) return <ErrorState message={(error as Error).message} onRetry={() => refetch()} />;

  return (
    <div className="max-w-2xl mx-auto">
      <div className="mb-8">
        <h1 className="text-3xl font-bold mb-2">Settings</h1>
        <p className="text-gray-500 dark:text-gray-400">
          Configure models, memory, and application preferences
        </p>
      </div>

      <div className="glass-card space-y-6">
        <h2 className="font-semibold flex items-center gap-2">
          <SettingsIcon className="w-5 h-5 text-brand-500" />
          Model Configuration
        </h2>

        <div>
          <label className="block text-sm font-medium mb-2">Default LLM Model</label>
          <input
            value={model}
            onChange={(e) => setModel(e.target.value)}
            className="input-field"
            placeholder="meta/llama-3.1-8b-instruct"
          />
          <p className="text-xs text-gray-400 mt-1">NVIDIA NIM model identifier</p>
        </div>

        <div>
          <label className="block text-sm font-medium mb-2">Embedding Model</label>
          <input
            value={settings?.embedding_model || ''}
            disabled
            className="input-field opacity-60"
          />
          <p className="text-xs text-gray-400 mt-1">Configured via environment variable</p>
        </div>

        <div>
          <label className="block text-sm font-medium mb-2">
            Short-Term Memory Limit: {memoryLimit} messages
          </label>
          <input
            type="range"
            min={5}
            max={50}
            value={memoryLimit}
            onChange={(e) => setMemoryLimit(Number(e.target.value))}
            className="w-full accent-brand-600"
          />
        </div>

        <div className="grid grid-cols-2 gap-4 text-sm">
          <div className="p-3 rounded-xl bg-gray-100 dark:bg-gray-800">
            <p className="text-gray-400">Max Agent Iterations</p>
            <p className="font-medium">{settings?.agent_max_iterations}</p>
          </div>
          <div className="p-3 rounded-xl bg-gray-100 dark:bg-gray-800">
            <p className="text-gray-400">Rate Limit</p>
            <p className="font-medium">{settings?.rate_limit_per_minute}/min</p>
          </div>
          <div className="p-3 rounded-xl bg-gray-100 dark:bg-gray-800">
            <p className="text-gray-400">Max Upload Size</p>
            <p className="font-medium">{settings?.max_upload_size_mb} MB</p>
          </div>
        </div>

        <button
          onClick={() => updateMutation.mutate()}
          disabled={updateMutation.isPending}
          className="btn-primary"
        >
          {saved ? (
            <>
              <Check className="w-5 h-5" />
              Saved!
            </>
          ) : (
            <>
              <Save className="w-5 h-5" />
              Save Settings
            </>
          )}
        </button>
      </div>

      <div className="glass-card mt-6">
        <h2 className="font-semibold mb-3">Providers</h2>
        <div className="space-y-2 text-sm">
          <div className="flex justify-between p-3 rounded-xl bg-gray-100 dark:bg-gray-800">
            <span>LLM Provider</span>
            <span className="text-brand-600 font-medium">NVIDIA NIM</span>
          </div>
          <div className="flex justify-between p-3 rounded-xl bg-gray-100 dark:bg-gray-800">
            <span>Vector Store</span>
            <span className="text-purple-600 font-medium">ChromaDB</span>
          </div>
          <div className="flex justify-between p-3 rounded-xl bg-gray-100 dark:bg-gray-800">
            <span>Search</span>
            <span className="text-green-600 font-medium">DuckDuckGo / Tavily</span>
          </div>
          <div className="flex justify-between p-3 rounded-xl bg-gray-100 dark:bg-gray-800">
            <span>Database</span>
            <span className="text-orange-600 font-medium">SQLite</span>
          </div>
        </div>
      </div>
    </div>
  );
}

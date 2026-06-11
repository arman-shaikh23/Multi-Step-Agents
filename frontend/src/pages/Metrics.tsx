import { useQuery } from '@tanstack/react-query';
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
  RadarChart, PolarGrid, PolarAngleAxis, PolarRadiusAxis, Radar, Legend,
} from 'recharts';
import { api } from '../api/client';
import { ChartSkeleton } from '../components/ui/LoadingSkeleton';
import EmptyState from '../components/ui/EmptyState';
import ErrorState from '../components/ui/ErrorState';
import { BarChart3 } from 'lucide-react';

const FRAMEWORK_COLORS: Record<string, string> = {
  langchain: '#22c55e',
  llamaindex: '#a855f7',
  pure_sdk: '#f97316',
};

const FRAMEWORK_NAMES: Record<string, string> = {
  langchain: 'LangChain',
  llamaindex: 'LlamaIndex',
  pure_sdk: 'Pure SDK',
};

export default function Metrics() {
  const { data: summary, isLoading, error, refetch } = useQuery({
    queryKey: ['metrics-summary'],
    queryFn: () => api.getMetricsSummary(),
  });

  const { data: recentRuns } = useQuery({
    queryKey: ['recent-runs'],
    queryFn: () => api.getRecentRuns(20),
  });

  const chartData = summary?.map((s) => ({
    name: FRAMEWORK_NAMES[s.framework] || s.framework,
    latency: s.avg_latency_ms,
    tokens: s.avg_tokens,
    toolCalls: s.avg_tool_calls,
    cost: s.avg_cost_usd * 1000000,
    runs: s.total_runs,
  })) ?? [];

  const radarData = summary?.map((s) => ({
    framework: FRAMEWORK_NAMES[s.framework] || s.framework,
    Latency: Math.min(100, s.avg_latency_ms / 100),
    Tokens: Math.min(100, s.avg_tokens / 10),
    'Tool Calls': Math.min(100, s.avg_tool_calls * 20),
    Runs: Math.min(100, s.total_runs * 5),
  })) ?? [];

  return (
    <div className="max-w-6xl mx-auto">
      <div className="mb-8">
        <h1 className="text-3xl font-bold mb-2">Metrics Dashboard</h1>
        <p className="text-gray-500 dark:text-gray-400">
          Compare framework performance across latency, tokens, and tool usage
        </p>
      </div>

      {error && <ErrorState message={(error as Error).message} onRetry={() => refetch()} />}

      {isLoading ? (
        <div className="grid md:grid-cols-2 gap-6">
          <ChartSkeleton />
          <ChartSkeleton />
        </div>
      ) : !summary?.length ? (
        <EmptyState
          icon={BarChart3}
          title="No metrics yet"
          description="Run agents in the playground to start collecting performance metrics."
        />
      ) : (
        <>
          <div className="grid md:grid-cols-3 gap-4 mb-8">
            {summary.map((s) => (
              <div key={s.framework} className="glass-card">
                <h3 className="font-semibold mb-3" style={{ color: FRAMEWORK_COLORS[s.framework] }}>
                  {FRAMEWORK_NAMES[s.framework] || s.framework}
                </h3>
                <div className="grid grid-cols-2 gap-2 text-sm">
                  <div>
                    <p className="text-gray-400">Avg Latency</p>
                    <p className="font-bold">{s.avg_latency_ms.toFixed(0)}ms</p>
                  </div>
                  <div>
                    <p className="text-gray-400">Avg Tokens</p>
                    <p className="font-bold">{s.avg_tokens.toFixed(0)}</p>
                  </div>
                  <div>
                    <p className="text-gray-400">Total Runs</p>
                    <p className="font-bold">{s.total_runs}</p>
                  </div>
                  <div>
                    <p className="text-gray-400">Avg Cost</p>
                    <p className="font-bold">${s.avg_cost_usd.toFixed(6)}</p>
                  </div>
                </div>
              </div>
            ))}
          </div>

          <div className="grid md:grid-cols-2 gap-6 mb-8">
            <div className="glass-card">
              <h3 className="font-semibold mb-4">Latency Comparison</h3>
              <ResponsiveContainer width="100%" height={300}>
                <BarChart data={chartData}>
                  <CartesianGrid strokeDasharray="3 3" opacity={0.1} />
                  <XAxis dataKey="name" />
                  <YAxis />
                  <Tooltip
                    contentStyle={{
                      background: 'rgba(17, 24, 39, 0.9)',
                      border: 'none',
                      borderRadius: '12px',
                    }}
                  />
                  <Bar dataKey="latency" fill="#0ea5e9" radius={[8, 8, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>

            <div className="glass-card">
              <h3 className="font-semibold mb-4">Framework Radar</h3>
              <ResponsiveContainer width="100%" height={300}>
                <RadarChart data={radarData}>
                  <PolarGrid />
                  <PolarAngleAxis dataKey="framework" />
                  <PolarRadiusAxis />
                  <Radar name="Performance" dataKey="Latency" stroke="#0ea5e9" fill="#0ea5e9" fillOpacity={0.3} />
                  <Radar name="Usage" dataKey="Runs" stroke="#a855f7" fill="#a855f7" fillOpacity={0.3} />
                  <Legend />
                </RadarChart>
              </ResponsiveContainer>
            </div>
          </div>

          {recentRuns && recentRuns.length > 0 && (
            <div className="glass-card">
              <h3 className="font-semibold mb-4">Recent Runs</h3>
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead>
                    <tr className="text-left text-gray-400 border-b border-gray-200 dark:border-gray-700">
                      <th className="pb-3 pr-4">Framework</th>
                      <th className="pb-3 pr-4">Query</th>
                      <th className="pb-3 pr-4">Latency</th>
                      <th className="pb-3 pr-4">Tokens</th>
                      <th className="pb-3">Tools</th>
                    </tr>
                  </thead>
                  <tbody>
                    {recentRuns.map((run) => (
                      <tr key={run.id as number} className="border-b border-gray-100 dark:border-gray-800">
                        <td className="py-3 pr-4 font-medium" style={{ color: FRAMEWORK_COLORS[run.framework as string] }}>
                          {FRAMEWORK_NAMES[run.framework as string] || run.framework as string}
                        </td>
                        <td className="py-3 pr-4 max-w-xs truncate">{run.query as string}</td>
                        <td className="py-3 pr-4">{(run.latency_ms as number).toFixed(0)}ms</td>
                        <td className="py-3 pr-4">
                          {(run.input_tokens as number) + (run.output_tokens as number)}
                        </td>
                        <td className="py-3">{run.tool_calls_count as number}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}
        </>
      )}
    </div>
  );
}

import { motion } from 'framer-motion';
import { Clock, Coins, Wrench, Brain, Database, AlertTriangle } from 'lucide-react';
import type { AgentRunResult } from '../../types';

const FRAMEWORK_LABELS: Record<string, { name: string; color: string }> = {
  langchain: { name: 'LangChain', color: 'from-green-500 to-emerald-600' },
  llamaindex: { name: 'LlamaIndex', color: 'from-purple-500 to-violet-600' },
  pure_sdk: { name: 'Pure SDK', color: 'from-orange-500 to-amber-600' },
};

interface Props {
  result: AgentRunResult;
  index: number;
}

export default function AgentResultCard({ result, index }: Props) {
  const fw = FRAMEWORK_LABELS[result.framework] || { name: result.framework, color: 'from-gray-500 to-gray-600' };

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: index * 0.15 }}
      className="glass-card flex flex-col h-full"
    >
      <div className={`inline-flex self-start px-3 py-1 rounded-lg bg-gradient-to-r ${fw.color} text-white text-sm font-medium mb-4`}>
        {fw.name}
      </div>

      {result.error && (
        <div className="flex items-center gap-2 text-amber-600 dark:text-amber-400 text-sm mb-3">
          <AlertTriangle className="w-4 h-4" />
          {result.error}
        </div>
      )}

      <div className="flex-1 prose dark:prose-invert prose-sm max-w-none mb-4">
        <p className="whitespace-pre-wrap text-sm leading-relaxed">{result.response}</p>
      </div>

      <div className="grid grid-cols-2 gap-2 text-xs mb-4">
        <Metric icon={Clock} label="Latency" value={`${result.latency_ms.toFixed(0)}ms`} />
        <Metric icon={Coins} label="Cost" value={`$${result.cost_estimate_usd.toFixed(6)}`} />
        <Metric icon={Wrench} label="Tool Calls" value={String(result.tool_calls.length)} />
        <Metric icon={Brain} label="Tokens" value={String(result.token_usage.total_tokens || 0)} />
        <Metric icon={Database} label="Memory Hits" value={String(result.memory_retrievals)} />
        <Metric icon={Clock} label="Retrieval" value={`${result.retrieval_time_ms.toFixed(0)}ms`} />
      </div>

      {result.tool_calls.length > 0 && (
        <details className="mb-3">
          <summary className="text-sm font-medium cursor-pointer text-brand-600 dark:text-brand-400">
            Tool Calls ({result.tool_calls.length})
          </summary>
          <div className="mt-2 space-y-2 max-h-40 overflow-y-auto">
            {result.tool_calls.map((tc, i) => (
              <div key={i} className="text-xs p-2 rounded-lg bg-gray-100 dark:bg-gray-800 font-mono">
                <span className="text-brand-500">{tc.tool_name}</span>
                <span className="text-gray-400 ml-2">({tc.duration_ms.toFixed(0)}ms)</span>
                <p className="text-gray-500 mt-1 truncate">{tc.output}</p>
              </div>
            ))}
          </div>
        </details>
      )}

      {result.reasoning_steps.length > 0 && (
        <details>
          <summary className="text-sm font-medium cursor-pointer text-brand-600 dark:text-brand-400">
            Reasoning Steps ({result.reasoning_steps.length})
          </summary>
          <div className="mt-2 space-y-1 max-h-40 overflow-y-auto">
            {result.reasoning_steps.map((step) => (
              <div key={step.step} className="text-xs p-2 rounded-lg bg-gray-100 dark:bg-gray-800">
                <span className="font-medium text-brand-500">{step.type}</span>
                <p className="text-gray-500 mt-0.5">{step.content}</p>
              </div>
            ))}
          </div>
        </details>
      )}
    </motion.div>
  );
}

function Metric({ icon: Icon, label, value }: { icon: typeof Clock; label: string; value: string }) {
  return (
    <div className="flex items-center gap-2 p-2 rounded-lg bg-gray-100/50 dark:bg-gray-800/50">
      <Icon className="w-3.5 h-3.5 text-gray-400" />
      <div>
        <p className="text-gray-400">{label}</p>
        <p className="font-medium">{value}</p>
      </div>
    </div>
  );
}

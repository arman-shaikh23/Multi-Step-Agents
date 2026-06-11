export type FrameworkType = 'langchain' | 'llamaindex' | 'pure_sdk' | 'all';

export interface ToolCallRecord {
  tool_name: string;
  input: Record<string, unknown>;
  output: string;
  duration_ms: number;
}

export interface ReasoningStep {
  step: number;
  type: string;
  content: string;
  timestamp: string;
}

export interface AgentRunResult {
  framework: FrameworkType;
  response: string;
  tool_calls: ToolCallRecord[];
  reasoning_steps: ReasoningStep[];
  latency_ms: number;
  token_usage: Record<string, number>;
  cost_estimate_usd: number;
  memory_retrievals: number;
  retrieval_time_ms: number;
  tool_execution_time_ms: number;
  sources: Array<Record<string, string>>;
  error?: string;
}

export interface AgentRunResponse {
  query: string;
  session_id: string;
  results: AgentRunResult[];
  total_latency_ms: number;
  run_id: string;
}

export interface MemoryEntry {
  id?: number;
  session_id: string;
  category: string;
  content: string;
  importance?: number;
  created_at?: string;
  score?: number;
}

export interface DocumentInfo {
  id: string;
  filename: string;
  chunk_count: number;
  uploaded_at: string;
  size_bytes: number;
}

export interface MetricsSummary {
  framework: string;
  avg_latency_ms: number;
  avg_tokens: number;
  total_runs: number;
  avg_tool_calls: number;
  avg_cost_usd: number;
}

export interface AppSettings {
  default_model: string;
  embedding_model: string;
  short_term_memory_limit: number;
  agent_max_iterations: number;
  rate_limit_per_minute: number;
  max_upload_size_mb: number;
}

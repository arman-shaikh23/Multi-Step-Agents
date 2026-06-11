const API_BASE = '/api';

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: {
      'Content-Type': 'application/json',
      ...options?.headers,
    },
    ...options,
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: response.statusText }));
    throw new Error(error.detail || `Request failed: ${response.status}`);
  }

  return response.json();
}

export const api = {
  health: () => request<{ status: string; version: string; model: string }>('/health'),

  runAgents: (body: {
    query: string;
    session_id?: string;
    frameworks?: string[];
    use_rag?: boolean;
    use_memory?: boolean;
  }) =>
    request<import('../types').AgentRunResponse>('/agents/run', {
      method: 'POST',
      body: JSON.stringify(body),
    }),

  getLongTermMemory: (sessionId?: string) =>
    request<import('../types').MemoryEntry[]>(
      `/memory/long-term${sessionId ? `?session_id=${sessionId}` : ''}`,
    ),

  saveMemory: (entry: import('../types').MemoryEntry) =>
    request<{ id: number; status: string }>('/memory/long-term', {
      method: 'POST',
      body: JSON.stringify(entry),
    }),

  searchMemory: (query: string, sessionId?: string) =>
    request<import('../types').MemoryEntry[]>('/memory/search', {
      method: 'POST',
      body: JSON.stringify({ query, session_id: sessionId }),
    }),

  deleteMemory: (id: number) =>
    request<{ status: string }>(`/memory/long-term/${id}`, { method: 'DELETE' }),

  getShortTermMemory: (sessionId: string) =>
    request<Array<{ role: string; content: string; timestamp: string }>>(
      `/memory/short-term/${sessionId}`,
    ),

  uploadDocument: async (file: File) => {
    const formData = new FormData();
    formData.append('file', file);
    const response = await fetch(`${API_BASE}/knowledge/upload`, {
      method: 'POST',
      body: formData,
    });
    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: response.statusText }));
      throw new Error(error.detail || 'Upload failed');
    }
    return response.json() as Promise<import('../types').DocumentInfo>;
  },

  getDocuments: () => request<import('../types').DocumentInfo[]>('/knowledge/documents'),

  deleteDocument: (id: string) =>
    request<{ status: string }>(`/knowledge/documents/${id}`, { method: 'DELETE' }),

  getKnowledgeStats: () =>
    request<{ document_count: number; chunk_count: number }>('/knowledge/stats'),

  getMetricsSummary: () => request<import('../types').MetricsSummary[]>('/metrics/summary'),

  getRecentRuns: (limit = 50) =>
    request<Array<Record<string, unknown>>>(`/metrics/recent?limit=${limit}`),

  getSettings: () => request<import('../types').AppSettings>('/settings'),

  updateSettings: (settings: Partial<import('../types').AppSettings>) =>
    request<import('../types').AppSettings>('/settings', {
      method: 'PATCH',
      body: JSON.stringify(settings),
    }),
};

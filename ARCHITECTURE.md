# Architecture

## System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        Frontend (React + Vite)                     │
│  Home │ Playground │ Memory │ Knowledge │ Metrics │ Settings    │
└────────────────────────────┬────────────────────────────────────┘
                             │ HTTP /api/*
┌────────────────────────────▼────────────────────────────────────┐
│                     FastAPI Backend (Python)                     │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────────────┐   │
│  │ Agents   │ │ Memory   │ │ RAG      │ │ Metrics/Settings │   │
│  │ API      │ │ API      │ │ API      │ │ API              │   │
│  └────┬─────┘ └────┬─────┘ └────┬─────┘ └────────┬─────────┘   │
│       │            │            │                 │              │
│  ┌────▼────────────▼────────────▼─────────────────▼─────────┐  │
│  │                    Agent Orchestrator                       │  │
│  │         (runs LangChain / LlamaIndex / Pure SDK)             │  │
│  └────┬────────────┬────────────┬──────────────────────────────┘  │
│       │            │            │                                  │
│  ┌────▼────┐  ┌────▼────┐  ┌───▼────┐  ┌──────────┐             │
│  │ Tools   │  │ Memory  │  │  RAG   │  │ NVIDIA   │             │
│  │ System  │  │ System  │  │ Engine │  │ NIM LLM  │             │
│  └─────────┘  └────┬────┘  └───┬────┘  └──────────┘             │
└────────────────────┼───────────┼──────────────────────────────────┘
                     │           │
              ┌──────▼──┐  ┌─────▼─────┐
              │ SQLite  │  │ ChromaDB  │
              └─────────┘  └───────────┘
```

## Agent Architecture

### LangChain Agent

```
User Query → ChatPromptTemplate → create_tool_calling_agent
    → AgentExecutor (max 8 iterations)
        → Tool Call (calculator | web_search | memory)
        → Observation → Next iteration or Final Answer
```

Uses `langchain_nvidia_ai_endpoints.ChatNVIDIA` and `StructuredTool` definitions.

### LlamaIndex Agent

```
User Query → FunctionAgent.run()
    → LLM decides tool calls
        → FunctionTool execution
        → Workflow continues until final response
```

Uses `llama_index.llms.nvidia.NVIDIA` and `FunctionAgent` workflow.

### Pure SDK Agent (Educational)

```
User Query
    ↓
Planner (LLM generates JSON plan)
    ↓
For each step:
    Tool Selector (LLM picks tool + params)
        ↓
    Tool Execution
        ↓
    Observation (stored)
    ↓
Reasoning Module (LLM synthesizes final answer)
```

No framework abstractions — demonstrates the core agent loop manually.

## Memory Architecture

### Short-Term Memory

- **Storage**: In-memory `deque` per session
- **Limit**: Last 20 messages (configurable)
- **Contents**: User and assistant messages with timestamps
- **Use**: Injected into agent context as conversation history

### Long-Term Memory

- **Storage**: SQLite (`long_term_memory` table)
- **Categories**: fact, preference, conversation
- **Operations**: save, retrieve, search (keyword overlap scoring)
- **Use**: Pre-loaded into agent context; agents can read/write via memory tool

```
┌──────────────┐     ┌───────────────────┐
│ Agent Query  │────▶│ Memory Search      │
└──────────────┘     │ (keyword matching) │
                     └────────┬──────────┘
                              │
                     ┌────────▼──────────┐
                     │ Context Injection  │
                     │ into Agent Prompt  │
                     └───────────────────┘
```

## Tool Architecture

| Tool | Input | Output |
|------|-------|--------|
| `calculator` | operation, operands | Numeric result |
| `web_search` | query, max_results | Title, URL, snippet list |
| `memory` | action (read/write/search) | Memory entries or confirmation |

All tools share a common schema format compatible with OpenAI function calling (used by NVIDIA NIM).

## RAG Architecture

```
PDF Upload
    ↓
PyPDF Text Extraction
    ↓
Chunking (512 chars, 64 overlap)
    ↓
BAAI/bge-small-en-v1.5 Embeddings
    ↓
ChromaDB Storage (cosine similarity)
    ↓
Query-time Retrieval (top-k=4)
    ↓
Context Injection + Source Citations
```

## Sequence Diagram: Agent Run

```mermaid
sequenceDiagram
    participant U as User
    participant F as Frontend
    participant API as FastAPI
    participant O as Orchestrator
    participant A as Agent
    participant L as NVIDIA NIM
    participant T as Tools
    participant M as Metrics DB

    U->>F: Submit query
    F->>API: POST /api/agents/run
    API->>O: run(request)
    
    par LangChain
        O->>A: LangChainAgent.run()
        A->>L: chat completion + tools
        A->>T: execute tools
        T-->>A: observations
        A-->>O: result
    and LlamaIndex
        O->>A: LlamaIndexAgent.run()
        A->>L: FunctionAgent workflow
        A-->>O: result
    and Pure SDK
        O->>A: PureSDKAgent.run()
        A->>L: plan → select → reason
        A-->>O: result
    end

    O->>M: save metrics
    O-->>API: AgentRunResponse
    API-->>F: JSON results
    F-->>U: Side-by-side comparison
```

## Data Flow: Comparison Dashboard

```
Agent Run → AgentMetric (SQLite)
    ↓
GET /api/metrics/summary → Aggregated by framework
    ↓
Recharts (Bar, Radar) → Visual comparison
```

## Scaling Strategy

| Component | Current | Scale Path |
|-----------|---------|------------|
| API | Single FastAPI process | Horizontal scaling behind load balancer |
| SQLite | Local file | Migrate to PostgreSQL |
| ChromaDB | Local persistent | Chroma server or managed vector DB |
| Short-term memory | In-process dict | Redis for multi-instance |
| Embeddings | Local sentence-transformers | Dedicated embedding service |
| LLM | NVIDIA NIM API | Multiple model endpoints, caching |

## Security

- API key stored in `.env`, never exposed to frontend
- Input validation via Pydantic schemas
- PDF magic-byte validation on upload
- File size limits (10MB)
- Rate limiting on agent endpoints (30/min default)
- CORS restricted to configured origins

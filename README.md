# Agent Framework Lab

A production-ready full-stack platform for comparing AI agent implementations across **LangChain**, **LlamaIndex**, and a **Pure SDK** (no framework) approach.

Run the same query through three different agent architectures and compare response quality, tool usage, latency, cost estimation, reasoning steps, and memory usage side-by-side.

![Agent Framework Lab](https://img.shields.io/badge/version-1.0.0-blue)
![Python](https://img.shields.io/badge/python-3.11+-green)
![React](https://img.shields.io/badge/react-18-blue)

## Screenshots

> Add screenshots after running the application locally. Key views:
> - **Home** — Platform overview and framework cards
> - **Playground** — Side-by-side agent comparison
> - **Metrics** — Latency and token usage charts
> - **Knowledge Base** — PDF upload and RAG management

## Features

- **Three Agent Frameworks** — LangChain tool-calling agent, LlamaIndex FunctionAgent, and educational Pure SDK loop
- **Dual Memory System** — Short-term (last 20 messages) and long-term (SQLite) memory
- **RAG Pipeline** — PDF upload → chunk → embed → ChromaDB → retrieval with source citations
- **Tool System** — Calculator, web search (DuckDuckGo/Tavily), and memory tools
- **Comparison Dashboard** — Recharts visualizations for latency, tokens, tool calls, and cost
- **NVIDIA NIM** — Powered by `meta/llama-3.1-8b-instruct` (free tier)
- **Modern UI** — Dark/light mode, glassmorphism, Framer Motion animations, responsive design
- **Production Practices** — Rate limiting, input validation, structured logging, comprehensive tests

## Tech Stack

| Layer | Technologies |
|-------|-------------|
| Frontend | React, Vite, Tailwind CSS, React Query, React Router, Framer Motion, Recharts |
| Backend | Python, FastAPI, SQLAlchemy, aiosqlite |
| AI | NVIDIA NIM, LangChain, LlamaIndex, Pure SDK |
| Database | SQLite |
| Vector Store | ChromaDB |
| Embeddings | sentence-transformers (BAAI/bge-small-en-v1.5) |
| Testing | Pytest, Vitest, React Testing Library |

## Prerequisites

- Python 3.11+ (3.13 supported; ChromaDB 1.5+ required)
- Node.js 18+
- [NVIDIA NIM API Key](https://build.nvidia.com/) (free)

## Installation

### 1. Clone and configure

```bash
git clone <repository-url>
cd mulit-Agent
cp .env.example .env
```

Edit `.env` and set your `NVIDIA_NIM_API_KEY`.

### 2. Backend setup

```bash
cd backend
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt
```

### 3. Frontend setup

```bash
cd frontend
npm install
```

## Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `NVIDIA_NIM_API_KEY` | Yes | — | NVIDIA NIM API key |
| `NVIDIA_NIM_BASE_URL` | No | `https://integrate.api.nvidia.com/v1` | NIM API endpoint |
| `DEFAULT_MODEL` | No | `meta/llama-3.1-8b-instruct` | LLM model |
| `TAVILY_API_KEY` | No | — | Tavily search fallback |
| `DATABASE_URL` | No | SQLite local | Database connection |
| `CHROMA_PERSIST_DIR` | No | `./data/chroma` | ChromaDB storage |
| `EMBEDDING_MODEL` | No | `BAAI/bge-small-en-v1.5` | Embedding model |
| `CORS_ORIGINS` | No | `http://localhost:5173` | Allowed origins |
| `RATE_LIMIT_PER_MINUTE` | No | `30` | API rate limit |

## Folder Structure

```
mulit-Agent/
├── backend/
│   ├── app/
│   │   ├── agents/          # LangChain, LlamaIndex, Pure SDK agents
│   │   ├── api/             # FastAPI routes
│   │   ├── memory/          # Short-term & long-term memory
│   │   ├── rag/             # PDF processing, ChromaDB, embeddings
│   │   ├── services/        # NIM client, metrics, prompts
│   │   ├── tools/           # Calculator, search, memory tools
│   │   ├── config.py
│   │   └── main.py
│   ├── tests/
│   ├── logs/
│   ├── data/
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── api/             # API client
│   │   ├── components/      # UI components
│   │   ├── pages/           # Route pages
│   │   └── types/
│   └── package.json
├── README.md
├── ARCHITECTURE.md
├── CHANGELOG.md
├── TESTING.md
└── PROMPTS.md
```

## Running Locally

### Start backend (port 8000)

```bash
cd backend
python run.py
```

### Start frontend (port 5173)

```bash
cd frontend
npm run dev
```

Open [http://localhost:5173](http://localhost:5173)

## Running Tests

See [TESTING.md](TESTING.md) for full details.

```bash
# Backend
cd backend
pytest

# Frontend
cd frontend
npm test
```

## Usage

1. Open the **Playground** page
2. Enter a query like: *"What is the latest information about AI agents and calculate 15% of 4500?"*
3. Toggle **Use Memory** and **Use RAG** as needed
4. Click **Compare Frameworks**
5. View side-by-side results with tool calls, reasoning steps, and metrics
6. Check the **Metrics** dashboard for aggregated performance data

## Troubleshooting

| Issue | Solution |
|-------|----------|
| `NVIDIA_NIM_API_KEY must be set` | Copy `.env.example` to `.env` and add your API key |
| Embedding model download slow | First run downloads `BAAI/bge-small-en-v1.5` (~130MB) |
| CORS errors | Ensure `CORS_ORIGINS` includes your frontend URL |
| Search returns no results | DuckDuckGo may rate-limit; set `TAVILY_API_KEY` as fallback |
| ChromaDB errors | Delete `backend/data/chroma` and restart |

## Architecture

See [ARCHITECTURE.md](ARCHITECTURE.md) for system design, sequence diagrams, and data flow.

## Future Improvements

- Streaming responses for real-time agent output
- Additional LLM providers and model selection UI
- Conversation history persistence
- Export comparison reports as PDF
- Docker Compose for one-command deployment
- WebSocket-based live metrics

## License

MIT

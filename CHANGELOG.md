# Changelog

All notable changes to Agent Framework Lab are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-06-10

### Added

#### Agent Frameworks
- **LangChain Agent** — Tool-calling agent with `create_tool_calling_agent`, `AgentExecutor`, structured tools, and conversation memory via `MessagesPlaceholder`
- **LlamaIndex Agent** — `FunctionAgent` workflow with NVIDIA LLM integration and function tools
- **Pure SDK Agent** — Educational manual implementation with Planner → Tool Selector → Tool Execution → Observation → Reasoning → Final Answer loop

#### Memory System
- Short-term memory with per-session deque (last 20 messages)
- Long-term memory in SQLite with save, retrieve, and keyword search
- Memory tool for agents (read, write, search actions)
- Memory Explorer UI page

#### RAG Support
- PDF upload with text extraction (PyPDF)
- Text chunking with configurable size and overlap
- BAAI/bge-small-en-v1.5 embeddings via sentence-transformers
- ChromaDB vector storage with cosine similarity retrieval
- Source citations in agent responses
- Knowledge Base management UI

#### Comparison Dashboard
- Side-by-side agent results in Playground
- Metrics persistence in SQLite
- Latency, token usage, tool calls, and cost tracking
- Recharts bar and radar chart visualizations
- Recent runs table

#### Tool System
- Calculator tool (add, subtract, multiply, divide, percentage, power, sqrt, evaluate)
- Web search tool (DuckDuckGo primary, Tavily free tier fallback)
- Memory tool (read, write, search)

#### Frontend
- React + Vite + Tailwind CSS application
- Dark/light mode with glassmorphism design
- Framer Motion animations
- Pages: Home, Playground, Memory, Knowledge, Metrics, Settings
- React Query for data fetching
- Loading skeletons, empty states, and error states
- Responsive layout with sidebar navigation

#### Backend
- FastAPI application with async SQLAlchemy
- NVIDIA NIM integration for all LLM calls
- Rate limiting with slowapi
- Structured logging (app, agent, error, metrics logs)
- Input validation and file upload security

#### Testing
- Backend: pytest unit and integration tests
- Frontend: Vitest component and integration tests
- Test documentation in TESTING.md

#### Documentation
- README.md with installation and usage guide
- ARCHITECTURE.md with system diagrams
- PROMPTS.md with all agent prompts
- TESTING.md with test instructions


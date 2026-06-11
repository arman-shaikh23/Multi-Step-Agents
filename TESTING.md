# Testing Guide

## Overview

Agent Framework Lab includes comprehensive test suites for both backend (Pytest) and frontend (Vitest + React Testing Library).

## Backend Tests

### Location

```
backend/tests/
├── conftest.py           # Fixtures and test environment
├── test_calculator.py    # Calculator tool unit tests
├── test_memory.py        # Memory system tests
├── test_api.py           # API integration tests
└── test_pdf_processor.py # PDF chunking tests
```

### Running Tests

```bash
cd backend

# Activate virtual environment first
.venv\Scripts\activate      # Windows
source .venv/bin/activate   # macOS/Linux

# Run all tests
pytest

# Verbose output
pytest -v

# With coverage report
pytest --cov=app --cov-report=html --cov-report=term-missing

# Run specific test file
pytest tests/test_calculator.py

# Run specific test
pytest tests/test_calculator.py::TestCalculator::test_percentage
```

### Expected Results

| Test Suite | Tests | Description |
|------------|-------|-------------|
| `test_calculator.py` | 9 | All math operations including edge cases |
| `test_memory.py` | 4 | Short-term limit, long-term save/search |
| `test_api.py` | 7 | Health, settings, memory, metrics endpoints |
| `test_pdf_processor.py` | 2 | Text chunking logic |

All tests should pass without requiring a live NVIDIA NIM API key (test key is set in `conftest.py`).

### Coverage Reports

After running with `--cov-report=html`, open `backend/htmlcov/index.html` in a browser.

Target coverage areas:
- `app/tools/` — 100% for calculator
- `app/memory/` — Core save/search operations
- `app/api/` — All endpoint smoke tests
- `app/rag/pdf_processor.py` — Chunking logic

## Frontend Tests

### Location

```
frontend/src/test/
├── setup.ts              # Vitest + jest-dom setup
├── App.test.tsx          # App routing and navigation
└── components.test.tsx   # UI component tests
```

### Running Tests

```bash
cd frontend

# Run all tests once
npm test

# Watch mode
npm run test:watch

# With coverage
npm run test:coverage
```

### Expected Results

| Test File | Tests | Description |
|-----------|-------|-------------|
| `App.test.tsx` | 2 | Home page render, navigation links |
| `components.test.tsx` | 2 | EmptyState and ErrorState components |

### Coverage Reports

Coverage output is generated in `frontend/coverage/` after running `npm run test:coverage`.

## Integration Testing (Manual)

### Agent Playground

1. Start backend and frontend
2. Navigate to Playground
3. Enter: `"Calculate 15% of 4500"`
4. Verify all three frameworks return results
5. Check tool calls include calculator

### Memory

1. Navigate to Memory page
2. Add a memory entry
3. Search for the entry
4. Delete the entry

### Knowledge Base

1. Upload a small PDF
2. Enable "Use RAG" in Playground
3. Ask a question about the PDF content
4. Verify source citations appear

### Metrics

1. Run several playground queries
2. Navigate to Metrics
3. Verify charts populate with data

## CI/CD Integration

Example GitHub Actions workflow:

```yaml
jobs:
  test-backend:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.11'
      - run: pip install -r backend/requirements.txt
      - run: cd backend && pytest --cov=app

  test-frontend:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: '20'
      - run: cd frontend && npm ci && npm test
```

## Troubleshooting Tests

| Issue | Solution |
|-------|----------|
| `NVIDIA_NIM_API_KEY` validation error | Tests set a dummy key in `conftest.py`; ensure you run from `backend/` |
| ChromaDB permission errors | Delete `backend/tests/test_chroma/` directory |
| Frontend jsdom errors | Ensure `@testing-library/jest-dom` is in devDependencies |
| Slow first test run | Embedding model may download on first import; subsequent runs are faster |

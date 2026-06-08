# Learning RAG

A Retrieval-Augmented Generation app for learning from uploaded PDF documents.

## Stack

- **Frontend** — Next.js 15, Tailwind CSS v4
- **Backend** — FastAPI (proxy, port 8000)
- **MCP Server** — FastAPI + LangGraph + Groq (port 8001)
- **Database** — PostgreSQL + pgvector
- **Embeddings** — SentenceTransformer (all-MiniLM-L6-v2)
- **LLM** — Llama 3.3 70B via Groq

## How it works

1. Upload a PDF — it gets parsed, chunked, embedded, and stored in PostgreSQL
2. Ask a question — the query is embedded and matched against stored chunks via cosine similarity
3. Top matching chunks are injected as context into the LLM prompt
4. The LLM answers strictly from the document context

## Setup

### Prerequisites

- Python 3.11+
- Node.js 18+
- PostgreSQL with pgvector extension
- Groq API key

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --port 8000 --reload
```

### MCP Server

```bash
cd mcp-server
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn http_api:app --port 8001 --reload
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

## Environment Variables

**backend/.env**
```
DATABASE_URL=postgresql://user:password@localhost:5432/dbname
MCP_SERVER_URL=http://localhost:8001
```

**mcp-server/.env**
```
DATABASE_URL=postgresql://user:password@localhost:5432/dbname
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=llama-3.3-70b-versatile
```

**frontend/.env.local**
```
NEXT_PUBLIC_API_URL=http://localhost:8000
```

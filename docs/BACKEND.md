# Backend Architecture

> FastAPI backend with modular structure. See [DB.md](./DB.md) for schema, [FRONTEND.md](./FRONTEND.md) for client integration.

---

## Project Structure

```
backend/
├── app/
│   ├── main.py              # FastAPI app + lifespan
│   ├── config.py            # Config loader (YAML + env)
│   ├── errors.py            # Error hierarchy
│   ├── constants.py         # Shared constants
│   │
│   ├── auth/                # Authentication module
│   │   ├── router.py        # /api/auth endpoints
│   │   └── service.py       # JWT, password hashing
│   │
│   ├── db/                  # Database layer
│   │   ├── connection.py    # MongoDB connection + auto-migrate
│   │   ├── models.py        # Pydantic models (→ DB.md)
│   │   └── migrations/      # Migration scripts
│   │       ├── runner.py    # CLI: migrate/rollback/status
│   │       ├── schema/      # Structural migrations
│   │       └── data/        # Seed data migrations
│   │
│   ├── chains/              # LangChain pipelines (NEW)
│   │   ├── base.py          # AbstractChain base class
│   │   ├── router.py        # Chain selection logic
│   │   └── pipelines/       # chat, rag, websearch chains
│   │
│   ├── llm/                 # LLM layer (LangChain)
│   │   └── factory.py       # get_llm, stream_llm, list_providers
│   │
│   ├── models/              # LLM Models management (NEW)
│   │   ├── router.py        # /api/models endpoints
│   │   ├── service.py       # Preference management
│   │   └── schemas.py       # Pydantic schemas
│   │
│   ├── sessions/            # Session module
│   │   ├── router.py        # REST endpoints
│   │   └── service.py       # Business logic
│   │
│   ├── chat/                # Chat module
│   │   ├── router.py        # WebSocket endpoint (/api/ws/chat)
│   │   └── service.py       # Chain orchestration
│   │
│   ├── files/               # File upload module
│   │   ├── router.py        # /api/files endpoints
│   │   ├── service.py       # Upload, storage
│   │   └── processor.py     # Docling + Qdrant indexing
│   │
│   ├── search/              # Abstract search module
│   │   ├── base.py          # AbstractSearchProvider
│   │   ├── factory.py       # Provider factory
│   │   └── duckduckgo.py    # DuckDuckGo implementation
│   │
│   ├── rag/                 # RAG module
│   │   ├── router.py        # /api/rag endpoints
│   │   └── service.py       # Qdrant operations
│   │
│   └── embeddings/          # Embeddings service
│       └── service.py       # LangChain embeddings
│
├── configs/                 # YAML configs per module
└── tests/
```


---

## Running

### Development

```bash
cd backend
pip install -r requirements.txt

# Set environment
export APP=chatbot
export ENV=local

# Run migrations (auto-runs on server start, or manual)
python -m app.db.migrations.runner migrate

# Start server
uvicorn app.main:app --reload --port 8000
```

### Docker

```bash
# Start dependencies
docker-compose up -d mongodb qdrant

# Run migrations manually before first start
APP=chatbot ENV=production python -m app.db.migrations.runner migrate

# Start server
docker-compose up backend
```

### Migration Commands

```bash
# Check status
APP=chatbot ENV=local python -m app.db.migrations.runner status

# Apply pending
APP=chatbot ENV=staging python -m app.db.migrations.runner migrate

# Rollback last
APP=chatbot ENV=production python -m app.db.migrations.runner rollback
```

---

## API Endpoints

### Sessions (REST)

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/sessions` | Create session |
| GET | `/api/sessions` | List sessions |
| GET | `/api/sessions/{id}` | Get with messages |
| DELETE | `/api/sessions/{id}` | Delete cascade |
| POST | `/api/sessions/{id}/clone` | Clone with messages |

### Chat (WebSocket)

| Endpoint | Description |
|----------|-------------|
| `ws://host/api/ws/chat/{session_id}` | Streaming chat |

> **Note:** WebSocket path includes `/api` prefix

**Protocol:**

```json
// Client → Server
{"content": "Hello", "provider": "openai", "model": "gpt-4o-mini"}

// Server → Client
{"type": "chunk", "content": "Hi"}
{"type": "done"}
{"type": "error", "message": "..."}
```

### Utility

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/providers` | List LLM providers |
| GET | `/health` | Health check |

---

## Recovery & Troubleshooting

### Database Recovery

```bash
# 1. Check migration status
APP=chatbot ENV=local python -m app.db.migrations.runner status

# 2. If migration stuck, check _migrations collection
mongosh chatdb --eval "db._migrations.find()"

# 3. Force re-run by removing migration record
mongosh chatdb --eval "db._migrations.deleteOne({migration_id: '001_initial_schema'})"

# 4. Drop conflicting indexes if needed
mongosh chatdb --eval "db.sessions.dropIndexes()"

# 5. Re-run migrations
python -m app.db.migrations.runner migrate
```

### Server Won't Start

1. Check MongoDB connection: `mongosh $MONGODB_URI`
2. Check migration status: `python -m app.db.migrations.runner status`
3. Check logs: migrations auto-run on connect, failures logged as warnings

### Index Conflicts

If you see `IndexOptionsConflict`:
```bash
# Drop old indexes first
mongosh chatdb --eval "
  db.sessions.dropIndexes();
  db.messages.dropIndexes();
  db.files.dropIndexes();
"
# Then re-run migration
python -m app.db.migrations.runner migrate
```

---

## Environment Variables

```bash
# Required
MONGODB_URI=mongodb://localhost:27017
MONGODB_DB=chatdb
OPENAI_API_KEY=sk-...

# Optional
ANTHROPIC_API_KEY=sk-ant-...
QDRANT_URL=http://localhost:6333
APP=chatbot
ENV=local
```

# AI Chat Agent

> 📖 **[Design Decisions & Thought Process](DESIGN.md)** - Tradeoffs, architecture choices, and non-functional requirements

A full-stack AI chat application with multi-provider LLM support, document RAG, and web search capabilities.

![Demo](docs/demo.gif)

## Features

- 🤖 **Multi-Provider LLM Support** - OpenAI (GPT-4o) and Anthropic (Claude)
- 💬 **Real-time Streaming** - WebSocket-based chat with token streaming
- 📄 **Document RAG** - Upload PDFs/DOCX, automatic chunking and vector indexing
- 🔍 **Web Search** - Integrated web search for real-time information
- 👥 **Multi-User** - JWT authentication with user sessions
- 🗂️ **Session Management** - Create, delete, clone chat sessions
- 🎨 **Modern UI** - React + Tailwind with dark theme

## Tech Stack

| Layer | Technology |
|-------|------------|
| Frontend | React 18, Vite, Tailwind CSS |
| Backend | FastAPI, Python 3.11 |
| Database | MongoDB 7 |
| Vector DB | Qdrant |
| LLM | LangChain, OpenAI, Anthropic |
| Document Processing | Docling |

## Quick Start

### Prerequisites
- Docker & Docker Compose
- OpenAI API key
- Anthropic API key (optional)

### 1. Clone and Configure

```bash
git clone https://github.com/vungods/iiinc-takehome-assignment.git
cd iiinc-takehome-assignment

# Copy example environment file
cp backend/chatbot_local.env.example backend/chatbot_local.env

# Edit and add your API keys
nano backend/chatbot_local.env
```

### 2. Start Services

```bash
docker compose up --build
```

### 3. Access Application

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Qdrant Dashboard**: http://localhost:6333/dashboard

### Demo Account

```
Email: demo@example.com
Password: demo123
```

## Project Structure

```
├── backend/                 # FastAPI backend
│   ├── app/
│   │   ├── auth/           # JWT authentication
│   │   ├── chains/         # LangChain pipelines
│   │   ├── chat/           # WebSocket chat
│   │   ├── files/          # Document upload & processing
│   │   ├── models/         # LLM model management
│   │   ├── sessions/       # Session CRUD
│   │   ├── search/         # Web search integration
│   │   └── rag/            # RAG/vector search
│   ├── configs/            # YAML configurations
│   └── tests/              # Pytest tests
│
├── frontend/               # React frontend
│   └── src/
│       ├── api/            # API client layer
│       ├── components/     # React components
│       ├── contexts/       # Auth & App state
│       ├── hooks/          # Custom hooks
│       └── pages/          # Page components
│
├── docs/                   # Documentation
│   ├── BACKEND.md          # Backend architecture
│   ├── FRONTEND.md         # Frontend architecture
│   └── DB.md               # Database schema
│
└── docker-compose.yml      # Full stack deployment
```

## Architecture

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   React     │────▶│   FastAPI   │────▶│  MongoDB    │
│   Frontend  │ WS  │   Backend   │     │  Database   │
└─────────────┘     └──────┬──────┘     └─────────────┘
                           │
              ┌────────────┼────────────┐
              ▼            ▼            ▼
        ┌─────────┐  ┌─────────┐  ┌─────────┐
        │ OpenAI  │  │ Qdrant  │  │  Web    │
        │ Claude  │  │ Vector  │  │ Search  │
        └─────────┘  └─────────┘  └─────────┘
```

## API Endpoints

### Authentication
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/login` | Login with email/password |
| POST | `/api/auth/register` | Register new user |

### Sessions
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/sessions` | List user sessions |
| POST | `/api/sessions` | Create new session |
| GET | `/api/sessions/{id}` | Get session with messages |
| DELETE | `/api/sessions/{id}` | Delete session |
| POST | `/api/sessions/{id}/clone` | Clone session |

### Chat (WebSocket)
| Endpoint | Description |
|----------|-------------|
| `ws://host/api/ws/chat/{session_id}` | Streaming chat |

### Files
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/files` | List user files |
| POST | `/api/files` | Upload file |
| DELETE | `/api/files/{id}` | Delete file |

### Models
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/models` | List available models |
| GET | `/api/models/preference` | Get user preference |
| PUT | `/api/models/preference` | Set user preference |

## Development

### Backend

```bash
cd backend
pip install -r requirements.txt

# Run migrations
python -m app.db.migrations.runner migrate

# Start server
uvicorn app.main:app --reload --port 8000

# Run tests
pytest tests/ -v
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

## Testing

```bash
# Backend unit tests
cd backend
pytest tests/unit/ -v

# Backend integration tests
pytest tests/integration/ -v

# Run all tests
pytest tests/ -v --cov=app
```

## Environment Variables

```bash
# Required
OPENAI_API_KEY=sk-...
MONGODB_URI=mongodb://localhost:27017
MONGODB_DB=chatdb

# Optional
ANTHROPIC_API_KEY=sk-ant-...
QDRANT_URL=http://localhost:6333
JWT_SECRET=your-secret-key
LOG_LEVEL=INFO
```

## Documentation

- [Backend Architecture](docs/BACKEND.md)
- [Frontend Architecture](docs/FRONTEND.md)
- [Database Schema](docs/DB.md)

## License

MIT

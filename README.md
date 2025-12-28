# AI Chat Agent

> 📖 **[Design Decisions & Thought Process](DESIGN.md)** - Tradeoffs, architecture choices, and non-functional requirements

A full-stack AI chat application with multi-provider LLM support, document RAG, and web search capabilities.

<video src="https://github.com/vungods/iiinc-takehome-assignment/raw/refs/heads/main/docs/demo.mp4" controls width="100%"></video>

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

---

## 🚀 Quick Start (Docker)

### Prerequisites
- Docker & Docker Compose
- OpenAI API key (required)
- Anthropic API key (optional)

### Step 1: Clone Repository

```bash
git clone https://github.com/vungods/iiinc-takehome-assignment.git
cd iiinc-takehome-assignment
```

### Step 2: Configure Environment

This project uses a multi-app config pattern: `{app}_{env}.env`

```bash
# Copy the example config for the chatbot app + local environment
cp backend/chatbot_local.env.example backend/chatbot_local.env

# Edit and add your API keys
nano backend/chatbot_local.env
```

> 💡 **Why `chatbot_local.env`?**
> The naming pattern `{app}_{env}.env` allows running multiple apps (chatbot, worker, admin) with different environments (local, staging, production). Docker Compose is pre-configured to use `chatbot_local.env` by default.

**Required keys in `chatbot_local.env`:**
```bash
OPENAI_API_KEY=sk-your-openai-key
ANTHROPIC_API_KEY=sk-ant-your-anthropic-key  # optional
SEARCH_PROVIDER=serper
SERPER_API_KEY=your-serper-key
```

### Step 3: Start All Services

```bash
docker compose up --build
```

Wait for all services to start (first build takes ~5 minutes).

### Step 4: Access Application

| Service | URL |
|---------|-----|
| **Frontend** | http://localhost:3000 |
| **Backend API** | http://localhost:8000 |
| **API Docs (Swagger)** | http://localhost:8000/docs |
| **Qdrant Dashboard** | http://localhost:6333/dashboard |

### Demo Account

```
Email: demo@example.com
Password: demo123
```

---

## 🛠️ Local Development (Without Docker)

### Backend

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Set environment variables (REQUIRED)
export APP=chatbot ENV=local

# Run migrations (one time)
python -m app.db.migrations.runner migrate

# Start server
uvicorn app.main:app --reload --port 8000
```

> ⚠️ **Important**: You must set `APP` and `ENV` environment variables before running the backend.

### Frontend

```bash
cd frontend
npm install && npm run dev
```

Frontend will be available at http://localhost:5173

### Required Services

```bash
# Start MongoDB and Qdrant only
docker compose up -d mongodb qdrant
```

---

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

---

## Testing

```bash
cd backend
pytest tests/ -v --cov=app
```

---

## Documentation

For detailed information, see:

- **[Backend Architecture](docs/BACKEND.md)** - API endpoints, modules, environment variables
- **[Frontend Architecture](docs/FRONTEND.md)** - Components, hooks, configuration
- **[Database Schema](docs/DB.md)** - MongoDB collections and indexes
- **[Design Decisions](DESIGN.md)** - Tradeoffs and architecture choices

## License

MIT

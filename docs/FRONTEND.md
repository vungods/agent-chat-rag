# Frontend Architecture

> React + Vite + Tailwind. See [BACKEND.md](./BACKEND.md) for API endpoints.

---

## Tech Stack

| Layer | Choice | Reason |
|-------|--------|--------|
| Framework | React 18 + Vite | Fast, modern tooling |
| Styling | Tailwind CSS v4 | Rapid development |
| Markdown | react-markdown + remark-gfm | Chat formatting |
| Code Highlight | react-syntax-highlighter | Code blocks |
| State | `useContext` + `useState` | Pure React, no deps |
| Streaming | Native WebSocket | Real-time chat |
| Icons | @heroicons/react | Consistent icons |

---

## Project Structure

```
frontend/
├── index.html              # Config loader (APP + ENV)
├── Dockerfile              # Docker build config
├── public/config/
│   ├── chatbot_local.js
│   ├── chatbot_staging.js
│   └── chatbot_production.js
│
├── src/
│   ├── App.tsx             # Main layout + routing
│   ├── main.tsx            # Entry point
│   ├── config.ts           # Type-safe config helper
│   ├── index.css           # Tailwind + animations
│   │
│   ├── types/              # TypeScript interfaces
│   │   └── index.ts        # Session, Message, User, etc.
│   │
│   ├── api/                # Centralized API layer
│   │   ├── client.ts       # Base fetch client + error handling
│   │   ├── auth.ts         # Login, register
│   │   ├── sessions.ts     # Session CRUD
│   │   ├── files.ts        # File upload/delete
│   │   ├── models.ts       # LLM model preferences
│   │   └── index.ts        # Barrel export
│   │
│   ├── utils/              # Helper functions
│   │   ├── format.ts       # Date, file size formatting
│   │   ├── cn.ts           # Classname merge utility
│   │   └── index.ts
│   │
│   ├── constants/          # App constants
│   │   ├── tools.ts        # Chat tool definitions
│   │   └── index.ts
│   │
│   ├── components/
│   │   ├── Sidebar.tsx         # Session list + CRUD
│   │   ├── ChatArea.tsx        # Messages + markdown
│   │   ├── InputBar.tsx        # Message input + tool selector
│   │   ├── ProviderSelector.tsx # LLM dropdown
│   │   │
│   │   ├── ui/                 # Reusable UI components
│   │   │   ├── Button.tsx      # Button with variants
│   │   │   ├── Spinner.tsx     # Loading spinner
│   │   │   ├── EmptyState.tsx  # Empty list state
│   │   │   └── index.ts
│   │   │
│   │   ├── common/             # Shared components
│   │   │   ├── Modal.tsx
│   │   │   ├── FileDropZone.tsx
│   │   │   └── FileUploadModal.tsx
│   │   │
│   │   └── documents/          # Document page components
│   │
│   ├── contexts/
│   │   ├── AuthContext.tsx     # Auth state + JWT handling
│   │   └── AppContext.tsx      # Global app state
│   │
│   ├── hooks/
│   │   ├── useChat.ts          # WebSocket chat hook
│   │   ├── useSessions.ts      # Sessions API hook
│   │   └── useFiles.ts         # Files API hook
│   │
│   └── pages/
│       ├── LoginPage.tsx       # Auth page
│       └── DocumentsPage.tsx   # Document management
│
└── vite.config.ts
```

---

## Features

### Authentication
- JWT-based login/register
- Token stored in localStorage
- Protected routes

### Chat
- Real-time streaming via WebSocket
- Support for OpenAI & Anthropic models
- Tool selection: Web Search, Knowledge Base
- Markdown rendering with syntax highlighting

### Documents
- File upload with drag & drop
- PDF/DOCX processing via Docling
- Vector indexing to Qdrant
- RAG search via Knowledge Base tool

### UI/UX
- Responsive design (mobile-first)
- Dark theme
- Gradient avatars and buttons
- Loading skeletons
- Relative time display ("2h ago")
- Smooth auto-scroll

---

## Supported Models

### OpenAI
- `gpt-4o-2024-11-20` (GPT-4o)
- `gpt-4o-mini-2024-07-18` (GPT-4o Mini)

### Anthropic
- `claude-sonnet-4-5` (Claude Sonnet 4.5)
- `claude-haiku-4-5` (Claude Haiku 4.5)

> Models are fetched from `/api/models` and stored in database.

---

## Configuration

### Environment-based Config

```js
// public/config/chatbot_local.js
window.CONFIG = {
  ENV: 'local',
  APP: 'chatbot',
  API_URL: '/api',
  WS_URL: 'ws://localhost:8000/api/ws',
  ENABLE_FILE_UPLOAD: true,
  ENABLE_RAG: true,
  ENABLE_WEB_SEARCH: true,
  DEBUG: true,
}
```

### Type-safe Access

```typescript
import { config } from './config'

config.apiUrl      // '/api'
config.wsUrl       // 'ws://...'
config.enableRag   // true
config.isProduction // false
```

---

## API Integration

### Using the API Layer

```typescript
import { sessionsApi, filesApi, authApi } from './api'

// Sessions
const sessions = await sessionsApi.list()
const session = await sessionsApi.create()

// Files
const file = await filesApi.upload(myFile)
await filesApi.delete(fileId)

// Auth
await authApi.login(email, password)
```

### WebSocket Chat

```typescript
const ws = new WebSocket(`${config.wsUrl}/chat/${sessionId}`)

// Send message
ws.send(JSON.stringify({
  content: "Hello",
  provider: "openai",
  model: "gpt-4o-2024-11-20",
  tool: "none"  // none | websearch | knowledge
}))

// Receive chunks
ws.onmessage = (event) => {
  const data = JSON.parse(event.data)
  // { type: 'chunk', content: '...' }
  // { type: 'done' }
  // { type: 'error', message: '...' }
}
```

---

## Development

```bash
cd frontend
npm install
npm run dev
# → http://localhost:5173
```

### Docker

```bash
docker compose up frontend
# → http://localhost:3000
```

### Build

```bash
npm run build  # → dist/
npm run preview  # Serve dist locally
```

---

## Key Files

| File | Purpose |
|------|---------|
| `types/index.ts` | All TypeScript interfaces |
| `api/client.ts` | Base API client with auth |
| `utils/format.ts` | Date/size formatting |
| `contexts/AuthContext.tsx` | JWT auth state |
| `contexts/AppContext.tsx` | Global app state |
| `hooks/useChat.ts` | WebSocket chat logic |

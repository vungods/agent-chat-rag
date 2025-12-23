## Technical Plan

Target: deliver a runnable AI chat agent within ~8–10 hours that meets the assignment asks (chat UI, LLM replies, web search, file-grounded answers, session management) with a small, easy-to-run stack.

### Scope and priorities
- Core flow: chat over WebSocket with streaming replies from two LLM providers available at launch (e.g., OpenAI + Anthropic), with a shared provider interface for future additions.
- Search: pluggable HTTP client for web snippets/links; specific provider/config can be filled in later.
- File RAG: ingest PDF/text, chunk, embed, and store vectors in Qdrant.
- Sessions: persist chat history and file metadata in MongoDB; support create/delete/clone.
- Delivery via docker-compose so services come up quickly for development; stretch: small test suite.

### Architecture (kept lean for speed)
- **Frontend (React/Vite)**: chat thread, file upload, session picker (new/delete/clone), model picker (two providers available).
- **Backend (FastAPI)**: HTTP for session CRUD + uploads; WebSocket for streaming chat.
- **Background work**: in-process asyncio tasks for ingestion, search, and retrieval to avoid extra infra.
- **Storage**: MongoDB (via docker-compose) for sessions/messages/files; S3 for uploaded file blobs; vector index externalized.
- **Vector store**: Qdrant (Docker for dev, Qdrant Cloud by switching endpoint/key). Alternatives with similar story: Weaviate, Milvus; Chroma/FAISS only as a fallback.
- **Search module**: pluggable client; concrete provider/config to be filled in a later iteration.

### Chat request flow
1. Client sends message via WebSocket (includes session_id).  
2. Backend gathers recent history, retrieved file chunks, and optional web search snippets.  
3. LLM is called with that context and streams tokens back over the WebSocket.  
4. Message plus citations/links are saved to MongoDB.

### File ingestion flow
1. Upload PDF/text over HTTP.  
2. Extract text, chunk, embed, store vectors in Qdrant and metadata in MongoDB.  
3. Associate chunks with the session for retrieval.

### Session management
- Create, delete, and clone sessions (history + file links).  
- Messages/files keyed by session_id in MongoDB; UI dropdown to switch.

### Getting started (planned commands)
- Requirements: Docker + docker-compose, Python 3.11+, Node 18+.  
- Env: copy `.env.example` to `.env`; set `OPENAI_API_KEY`, second provider key (e.g., `ANTHROPIC_API_KEY`), S3 creds/bucket for uploads, and search API key once chosen.  
- Bring up stack: `docker-compose up --build` (FastAPI, MongoDB, Qdrant, and any helper services).  
- Frontend (if run locally): `npm install && npm run dev`.  
- Use: open UI, create a session, upload a file, ask a question, observe streamed answer; switch between the two providers.

### Testing (minimal but useful)
- API tests for session CRUD and upload endpoints.  
- Unit test for retrieval (embed + top-k search).  
- Manual pass: start stack via docker-compose, create session, upload PDF, ask, see grounded answer, switch provider, delete/clone session.

### Future improvements after MVP
- Add more providers (e.g., Gemini) and a richer provider registry.  
- Swap in Redis/MQ + hosted vector DB for scale; add tracing (OpenTelemetry/LangSmith).  
- Harden auth/rate limits; improve retries and error handling.

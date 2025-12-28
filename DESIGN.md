# Design Decisions & Thought Process

> This document describes my thought process, the tradeoffs I considered, and the non-functional requirements I believe are essential for this application.

---

## Table of Contents

1. [Real-time Communication](#1-real-time-communication-websocket-vs-sse)
2. [LLM Response Strategy](#2-llm-response-strategy)
3. [Document Processing](#3-document-processing)
4. [Vector Database & Embedding](#4-vector-database--embedding)
5. [Web Search Integration](#5-web-search-integration)
6. [LLM Framework](#6-llm-framework)
7. [Authentication](#7-authentication)
8. [File Storage](#8-file-storage)
9. [Database & Migration](#9-database--migration)

---

## 1. Real-time Communication: WebSocket vs SSE

### Why WebSocket?

I chose **WebSocket** over Server-Sent Events (SSE) for real-time chat communication.

| Aspect | WebSocket | SSE |
|--------|-----------|-----|
| Direction | Bi-directional | Server → Client only |
| Latency | Lower (persistent connection) | Higher (HTTP overhead) |
| Protocol | ws:// / wss:// | HTTP with keep-alive |
| Browser Support | Excellent | Good (no IE) |
| Complexity | Higher | Simpler |

### Pros of WebSocket
- **Bi-directional**: Client can send messages anytime without new HTTP request
- **Low latency**: Persistent connection eliminates handshake overhead
- **Efficient**: Less bandwidth for real-time streaming

### Cons of WebSocket
- **Complexity**: Requires connection management, reconnection logic
- **Load balancer**: Needs sticky sessions or special configuration
- **Debugging**: Harder to inspect than HTTP requests

### SSE Advantages (Alternative)
- **Simpler**: Standard HTTP, easier debugging
- **Auto-reconnect**: Built-in browser support
- **Firewall friendly**: Works through proxies

### Scaling Strategy (In the future): Redis Pub/Sub

For horizontal scaling in the future, the architecture supports **Redis Pub/Sub**:

```
┌─────────┐     ┌─────────┐     ┌─────────┐
│ Client  │────▶│ Server1 │────▶│  Redis  │
└─────────┘     └─────────┘     │ Pub/Sub │
                                └────┬────┘
┌─────────┐     ┌─────────┐          │
│ Client  │────▶│ Server2 │◀─────────┘
└─────────┘     └─────────┘
```

**Trade-off**: Redis Pub/Sub adds a single point of potential bottleneck. At very high scale, may need Kafka + Redis Cluster.

---

## 2. LLM Response Strategy

### Streaming Response

Using **streaming response** when the LLM model supports it:

- **First token latency**: User sees response immediately (~200ms)
- **Perceived performance**: Much faster UX than waiting for full response
- **Memory efficient**: No need to buffer entire response

**Trade-off**: Slightly more complex error handling.

---

## 3. Document Processing

### Markdown as Standard Format

**Markdown** as the standard format for both input processing and output display:

- **Universal**: Works across all LLM providers
- **Rich formatting**: Supports code blocks, tables, lists
- **Frontend rendering**: Easy to render with react-markdown

### Document Conversion Tools

#### Primary: Docling
[github.com/docling-project/docling](https://github.com/docling-project/docling)

| Pros | Cons |
|------|------|
| High accuracy conversion | Slower processing time |
| Detects tables, figures | Heavier dependencies |
| Multi-format support (PDF, DOCX, PPTX) | |

#### Alternative: MarkItDown
[github.com/microsoft/markitdown](https://github.com/microsoft/markitdown)

| Pros | Cons |
|------|------|
| Fast processing | Less accurate for complex layouts |
| Lightweight | Limited object detection |

### Future: Hybrid Approach

```
Document → Simple text? → MarkItDown (fast)
        → Complex layout? → Docling (accurate)
```

**Note**: I dont use Rule-based parsing due to complexity (especially DOCX varied layouts, PDF with multiple unpredicted layouts).

---

## 4. Vector Database & Embedding

### Why Qdrant?

Selected **Qdrant** for vector storage:

| Feature | Advantage |
|---------|-----------|
| **ANN Algorithm** | HNSW - high quality approximate nearest neighbor |
| **Query Speed** | Optimized for low-latency retrieval |
| **Flexibility** | Per-collection configuration, filtering |
| **Deployment** | Docker, Cloud, or embedded |

### Embedding Strategy

Using **OpenAI text-embedding-3-small** (1536 dimensions):

```python
EMBEDDING_MODEL = os.environ.get("EMBEDDING_MODEL", "text-embedding-3-small")
embeddings = OpenAIEmbeddings(model=EMBEDDING_MODEL)
```

**Chunking**: ~1000 chars with 200 overlap.

### Cloud Alternatives

For production: **AWS Kendra** (managed) or **Pinecone** (auto-scaling).

---

## 5. Web Search Integration

### Implemented: DuckDuckGo + SerpAPI

Two providers implemented:

| Provider | Status | Notes |
|----------|--------|-------|
| **DuckDuckGo** | Implemented | Free, no API key, BeautifulSoup for content extraction |
| **SerpAPI** | **Used for demo** | Google results, structured snippets, better accuracy |

**Current demo uses SerpAPI** for more reliable results.

### Challenges

| Issue | Solution |
|-------|----------|
| Anti-bot sites | Skip or use headless browser |
| Token overflow | Truncate content, smart summarization |
| Complex pages | BeautifulSoup extraction + cleanup |

---

## 6. LLM Framework

### Why LangChain?

Selected **LangChain** for LLM orchestration:

| Feature | Benefit |
|---------|---------|
| **Provider abstraction** | Easy switch between OpenAI, Anthropic |
| **Chain composition** | Build complex pipelines |
| **LangSmith tracing** | Debug and monitor chains |
| **Prompt Hub** | Centralized prompt management |

### Configured Providers

- **OpenAI**: GPT-4o, GPT-4o-mini
- **Anthropic**: Claude Sonnet 4.5, Claude Haiku 4.5

---

## 7. Authentication

### Current: JWT Token

Using **JWT** for stateless authentication:

**Trade-off**: Simple, stateless, but requires careful secret management.

### Future: Auth0 / OAuth

For production: **Auth0** (managed), **Firebase Auth**.

---

## 8. File Storage
Current: Local Filesystem Future: Cloud Storage

### Current: Local Filesystem

Files are stored in a local directory (`/uploads`) and tracked via MongoDB metadata.

- **Pros**: No external dependency, zero cost, simple implementation.
- **Cons**: Not horizontally scalable; requires persistent volume management.

### Future: Cloud Storage: AWS Cloudfront + S3 service for file storage and CDN


| Service | Benefit |
|---------|---------|
| **AWS S3** | Scalable, CDN integration |
| **CloudFront** | Static file CDN |
| **Pre-signed URLs** | Secure direct uploads |

---

## 9. Database & Migration

### MongoDB Schema

| Collection | Purpose |
|------------|---------|
| `users` | Authentication, profiles |
| `sessions` | Chat sessions per user |
| `messages` | Chat history with citations |
| `files` | Document metadata |
| `llm_models` | Available models config |

### Migration System

```
migrations/
├── schema/          # Structural changes
└── data/            # Seed data
```

**Features**: Version tracking, up/down migrations, CLI support.

### Soft Delete Pattern

```python
{"is_deleted": False, "deleted_at": None}
```

---

## Non-Functional Requirements

| Requirement | Implementation |
|-------------|----------------|
| **Latency** | WebSocket streaming |
| **Scalability** | Stateless backend, Redis ready |
| **Reliability** | Soft delete, migration rollback |
| **Security** | JWT auth, bcrypt passwords |
| **Observability** | LangSmith tracing |

---

## Future Improvements

### Infrastructure & Scaling
- **Kafka + Redis Pub/Sub** - WebSocket scaling across multiple instances
- **S3 + CloudFront** - File storage and CDN for static assets
- **Caching layer** - Redis cache for repeated embeddings/searches

### AI/ML Enhancements
- **Hybrid document processing** - MarkItDown (fast) + Docling (accurate)
- **Multilingual document support** - Detect input language for better indexing and retrieval accuracy
- **Query classification** - Route queries to optimized prompts
- **MCP Tools** - Model Context Protocol for agent tool integration

### Security & Auth
- **Auth0/OAuth** - Enterprise SSO, social login, MFA
- **Rate limiting** - Per user/API key throttling

---

## Appendix: Scalable Configuration Pattern

### `{APP_NAME}_{ENV}` Convention

```bash
# Environment files
chatbot_local.env      # Local development
chatbot_staging.env    # Staging environment
chatbot_production.env # Production

# Config files
configs/chatbot_config.yml
```

### Benefits

| Benefit | Description |
|---------|-------------|
| **Multi-env** | Same codebase, different configs per environment |
| **Multi-app** | Support different apps (chatbot, admin, worker) |
| **Server + Worker** | Separate configs for API server vs background workers |
| **12-Factor** | Environment-based configuration |

```python
APP = os.environ.get("APP", "chatbot")
ENV = os.environ.get("ENV", "local")
env_file = f"{APP}_{ENV}.env"
config_file = f"configs/{APP}_config.yml"
```

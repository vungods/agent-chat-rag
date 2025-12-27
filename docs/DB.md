# Database Schema

> MongoDB collections for the chat application. Xem [BACKEND.md](./BACKEND.md) cho migrations.

---

## Collections

### users
| Field | Type | Description |
|-------|------|-------------|
| `id` | string | Primary key |
| `email` | string | Unique email |
| `password_hash` | string | Bcrypt hash |
| `name` | string | Display name |
| `role` | enum | `user` \| `admin` |
| `created_at` | datetime | Registration time |
| `is_deleted` | boolean | Soft delete flag |
| `deleted_at` | datetime? | When soft deleted |

**Indexes:**
- `idx_users_email` (unique)

---

### sessions
| Field | Type | Description |
|-------|------|-------------|
| `id` | string | UUID primary key |
| `user_id` | string | FK to users.id |
| `created_at` | datetime | Session creation time |
| `metadata` | object | Custom metadata (title, tags, etc) |
| `is_deleted` | boolean | Soft delete flag |
| `deleted_at` | datetime? | When soft deleted |

**Indexes:**
- `idx_sessions_id` (unique)
- `idx_sessions_user_id`
- `idx_sessions_created_at`
- `idx_sessions_is_deleted`

---

### messages
| Field | Type | Description |
|-------|------|-------------|
| `id` | string | UUID primary key |
| `session_id` | string | FK to sessions.id |
| `role` | enum | `user` \| `assistant` |
| `content` | string | Message content |
| `citations` | array | RAG citations (source, content, chunk_id) |
| `provider` | string? | LLM provider |
| `model` | string? | LLM model |
| `created_at` | datetime | Message time |
| `is_deleted` | boolean | Soft delete flag |
| `deleted_at` | datetime? | When soft deleted |

**Indexes:**
- `idx_messages_id` (unique)
- `idx_messages_session_created` (session_id + created_at)
- `idx_messages_is_deleted`

---

### files
| Field | Type | Description |
|-------|------|-------------|
| `id` | string | UUID primary key |
| `user_id` | string | FK to users.id |
| `filename` | string | Original filename |
| `storage_path` | string | Local file path |
| `content_type` | string | MIME type |
| `size_bytes` | int | File size |
| `chunk_count` | int | Chunks indexed in Qdrant |
| `status` | enum | `processing` \| `ready` \| `error` |
| `error_message` | string? | Error details if failed |
| `created_at` | datetime | Upload time |
| `is_deleted` | boolean | Soft delete flag |
| `deleted_at` | datetime? | When soft deleted |

**Indexes:**
- `idx_files_id` (unique)
- `idx_files_user_id`
- `idx_files_is_deleted`

---

### llm_models
| Field | Type | Description |
|-------|------|-------------|
| `id` | string | UUID primary key |
| `provider` | enum | `openai` \| `anthropic` |
| `model_id` | string | API model ID (unique) |
| `display_name` | string | Human-readable name |
| `is_active` | boolean | Available in UI |
| `order` | int | Sort order |
| `created_at` | datetime | When added |

**Indexes:**
- `idx_llm_models_model_id` (unique)

---

### user_model_preferences
| Field | Type | Description |
|-------|------|-------------|
| `id` | string | UUID primary key |
| `user_id` | string | FK to users.id (unique) |
| `provider` | string | Preferred provider |
| `model_id` | string | Preferred model |
| `updated_at` | datetime | Last update |

---

### _migrations
| Field | Type | Description |
|-------|------|-------------|
| `migration_id` | string | Migration identifier |
| `description` | string | What migration does |
| `type` | enum | `schema` \| `data` |
| `applied_at` | datetime | When applied |

---

## Migrations

| Type | ID | Description |
|------|-----|-------------|
| schema | `20251201_001_initial_schema` | Create collections, validation, indexes |
| schema | `20251201_002_add_soft_delete` | Add is_deleted, deleted_at fields |
| schema | `20251201_003_add_users` | Add users collection + auth |
| data | `20251227_001_seed_llm_models` | Seed OpenAI & Anthropic models |
| data | `20251227_002_seed_demo_user` | Create demo user for testing |

### Commands
```bash
# Check status
python -m app.db.migrations.runner status

# Apply all pending
python -m app.db.migrations.runner migrate

# Apply only schema migrations
python -m app.db.migrations.runner migrate --type schema

# Apply only data migrations
python -m app.db.migrations.runner migrate --type data

# Rollback last migration
python -m app.db.migrations.runner rollback
```

---

## Soft Delete

All DELETE operations → soft delete:
```python
# Instead of
await db.sessions.delete_one({"id": id})

# Now
await db.sessions.update_one({"id": id}, soft_delete_update())
```

All queries filter deleted records:
```python
db.sessions.find({"is_deleted": {"$ne": True}})
# Or use helper:
db.sessions.find(not_deleted_filter())
```

---

## Vector Database (Qdrant)

Per-user collections for document search:

**Collection naming:** `user_docs_{user_id}`

**Point schema:**
| Field | Type | Description |
|-------|------|-------------|
| `id` | UUID | Chunk identifier |
| `vector` | float[1536] | OpenAI embedding |
| `payload.file_id` | string | Source file ID |
| `payload.filename` | string | Original filename |
| `payload.text` | string | Chunk text |
| `payload.chunk_index` | int | Position in document |

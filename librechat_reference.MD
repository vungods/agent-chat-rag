# LibreChat Architecture Reference

Tài liệu tham khảo cấu trúc best practices của LibreChat cho bài tập AI Agent Chat.

---

## 📁 Cấu Trúc Thư Mục Chính

```
LibreChat/
├── packages/           # Shared code packages (monorepo)
│   ├── data-schemas/   # MongoDB schemas & types
│   └── data-provider/  # API clients, validation schemas (Zod)
├── client/             # React Frontend (Vite + TailwindCSS)
│   └── src/
│       ├── components/ # UI Components
│       ├── hooks/      # Custom React hooks
│       ├── store/      # State management (Jotai)
│       └── data-provider/ # API hooks (TanStack Query)
└── api/                # Node.js Backend
    ├── models/         # Database operations
    ├── server/         # Express routes & middleware
    └── strategies/     # Auth strategies
```

---

## 🗄️ Database Structure (MongoDB)

### Core Collections

#### 1. **Conversation** (Session)
```javascript
{
  conversationId: String,    // UUID, primary key
  user: String,              // User ID
  title: String,             // "New Chat" default
  messages: [ObjectId],      // References to Message docs
  endpoint: String,          // "openAI", "anthropic", "google"
  model: String,             // "gpt-4o", "claude-3"
  files: [String],           // Attached file IDs
  tags: [String],            // User labels
  agent_id: String,          // If using custom agent

  // Timestamps
  createdAt: Date,
  updatedAt: Date,
  expiredAt: Date,           // TTL for temp chats
}
// Indexes
// - { conversationId: 1, user: 1 } unique
// - { expiredAt: 1 } TTL
```

#### 2. **Message**
```javascript
{
  messageId: String,         // UUID, primary key
  conversationId: String,    // FK to Conversation
  user: String,              // User ID
  parentMessageId: String,   // For threading (tree structure)

  sender: String,            // "user" | "assistant" | model name
  text: String,              // Message content
  isCreatedByUser: Boolean,  // true = user, false = AI

  model: String,             // Model used for response
  endpoint: String,          // Provider used
  tokenCount: Number,        // Token usage tracking

  // Rich content
  content: [Mixed],          // Multi-modal content parts
  files: [Mixed],            // Attached files
  attachments: [Mixed],      // Tool outputs, images

  // Metadata
  error: Boolean,            // If generation failed
  unfinished: Boolean,       // If streaming incomplete
  finish_reason: String,     // "stop", "length", etc

  feedback: {
    rating: "thumbsUp" | "thumbsDown",
    text: String,
  },

  // Timestamps
  createdAt: Date,
  updatedAt: Date,
  expiredAt: Date,
}
// Indexes
// - { messageId: 1, user: 1 } unique
// - { conversationId: 1 }
```

#### 3. **File** (User Uploads)
```javascript
{
  user: ObjectId,            // FK to User
  conversationId: String,    // FK to Conversation
  file_id: String,           // UUID, primary key

  filename: String,          // Original filename
  filepath: String,          // Storage path
  bytes: Number,             // File size
  type: String,              // MIME type

  // For RAG/Knowledge
  embedded: Boolean,         // If vectorized
  text: String,              // Extracted text content
  context: String,           // Summary/description

  source: String,            // "local", "google", "azure"

  // Image-specific
  width: Number,
  height: Number,

  // Timestamps
  createdAt: Date,
  expiresAt: Date,           // TTL for temp files (1 hour)
}
```

#### 4. **User**
```javascript
{
  email: String,             // Unique, required
  name: String,
  username: String,
  password: String,          // Hashed, select: false

  role: String,              // "USER" | "ADMIN"
  provider: String,          // "local", "google", "github"

  // OAuth IDs
  googleId: String,
  githubId: String,
  // ... other providers

  // 2FA
  twoFactorEnabled: Boolean,
  totpSecret: String,
  backupCodes: [{ codeHash, used, usedAt }],

  // Session tokens
  refreshToken: [{ refreshToken }],

  createdAt: Date,
  updatedAt: Date,
}
```

---

## 🎨 UI Component Structure

### Hierarchy cho Chat View

```
ChatView
├── Header              # Session title, model selector
├── MessagesView        # Scrollable message list
│   └── Message[]       # Individual messages
│       ├── MessageContent
│       ├── CodeBlock
│       └── Attachments
├── ChatForm            # Input area
│   ├── TextareaAutosize
│   ├── FileUpload
│   └── ModelSelector
├── ConversationStarters # Quick prompts (landing page)
└── Footer              # Branding, links
```

### State Management (Jotai Atoms)

```typescript
// client/src/store/
store/
├── families.ts       # Parameterized atoms (per-conversation state)
├── submission.ts     # Current message submission state
├── endpoints.ts      # Active endpoint/model
├── settings.ts       # User preferences
└── agents.ts         # Custom agent state

// Key atoms
submissionByIndex(index)    // Current submission per chat
conversationByIndex(index)  // Active conversation
messagesAtom                // All messages for current convo
```

### Key React Patterns Used

1. **Context Providers** cho chat operations:
```tsx
<ChatFormProvider>      {/* react-hook-form */}
  <ChatContext.Provider>  {/* Chat helpers */}
    <AddedChatContext.Provider>  {/* Multi-response */}
      <ChatView />
    </AddedChatContext.Provider>
  </ChatContext.Provider>
</ChatFormProvider>
```

2. **Custom Hooks** cho data fetching:
```typescript
// TanStack Query hooks
useGetMessagesByConvoId(conversationId)
useCreateConversation()
useDeleteConversation()
useUpdateConversationMutation()
```

3. **SSE Hook** cho streaming:
```typescript
useSSE(submission, chatHelpers, isAddedResponse)
```

---

## 🔑 Key Best Practices từ LibreChat

### 1. Session Management

```typescript
// Clone session = copy conversation + all messages
const cloneConversation = async (conversationId) => {
  const newConvoId = uuidv4();
  const original = await getConvo(user, conversationId);
  const messages = await getMessages({ conversationId });

  // Copy with new IDs
  await saveConvo({ ...original, conversationId: newConvoId });
  await bulkSaveMessages(messages.map(m => ({
    ...m,
    messageId: uuidv4(),
    conversationId: newConvoId,
  })));
};

// Delete = cascade to messages
const deleteConvos = async (user, filter) => {
  const convos = await Conversation.find(filter);
  await deleteMessages({ conversationId: { $in: convoIds } });
  await Conversation.deleteMany(filter);
};
```

### 2. Message Threading (Tree Structure)

```typescript
// Messages form a tree via parentMessageId
const buildTree = ({ messages, fileMap }) => {
  // Root messages have parentMessageId = null/undefined
  // Each branch = a response variant
  return buildMessageTree(messages);
};
```

### 3. Multi-LLM Provider

```typescript
// Schema validation for providers
const Providers = {
  OPENAI: 'openai',
  ANTHROPIC: 'anthropic',
  GOOGLE: 'google',
  AZURE: 'azure',
  CUSTOM: 'custom',
  // ...
};

// Dynamic endpoint selection
const getClient = (endpoint, model) => {
  switch(endpoint) {
    case 'openAI': return new OpenAIClient(config);
    case 'anthropic': return new AnthropicClient(config);
    case 'google': return new GoogleClient(config);
  }
};
```

### 4. File Upload Flow

```
User uploads →
  Frontend: FormData POST →
  Backend: Multer middleware →
  Storage (local/S3) →
  DB File record →
  Return file_id →
  Attach to message
```

---

## 🚀 Gợi Ý Cho Bài Tập Của Bạn

### Simplified DB Schema

```python
# SQLite/PostgreSQL approach (simpler than MongoDB)

class Session:
    id: str (UUID)
    user_id: str
    title: str = "New Chat"
    model: str = "gpt-4o"
    provider: str = "openai"  # openai, anthropic, google
    created_at: datetime
    updated_at: datetime

class Message:
    id: str (UUID)
    session_id: str (FK)
    parent_id: str (FK, nullable)  # For threading
    role: str  # "user" | "assistant"
    content: str
    model: str
    token_count: int
    created_at: datetime

class File:
    id: str (UUID)
    session_id: str (FK)
    filename: str
    content_type: str
    storage_path: str
    extracted_text: str (nullable)
    created_at: datetime
```

### Minimal UI Components

```
App
├── Sidebar
│   ├── NewChatButton
│   ├── SessionList
│   │   └── SessionItem (title, delete, clone actions)
│   └── ModelSelector
├── ChatArea
│   ├── MessageList
│   │   └── MessageBubble (user/assistant styling)
│   ├── FilePreview (uploaded files)
│   └── InputBar
│       ├── Textarea
│       ├── FileUploadButton
│       └── SendButton
└── SettingsModal
    └── ProviderSelector (GPT/Claude/Gemini)
```

### Core API Endpoints

```
POST   /sessions              # Create new session
GET    /sessions              # List user sessions
GET    /sessions/:id          # Get session with messages
DELETE /sessions/:id          # Delete session
POST   /sessions/:id/clone    # Clone session

POST   /messages              # Send message (streaming response)
DELETE /messages/:id          # Delete message

POST   /files                 # Upload file
GET    /files/:id             # Get file content
DELETE /files/:id             # Delete file
```

---

## 📋 Checklist Cho Bài Tập

### Functional Requirements

- [ ] Web Chat UI responsive
- [ ] Message history chronological
- [ ] File upload (PDF, text)
- [ ] Session persistence (context across messages)
- [ ] Create new session
- [ ] Delete session
- [ ] Clone session with history
- [ ] LLM processing
- [ ] Internet search integration
- [ ] File content extraction for RAG
- [ ] Multi-provider switching (GPT/Claude/Gemini)

### Bonus Points

- [ ] Clean code + tests
- [ ] Scalability considerations
- [ ] Docker Compose setup
- [ ] README with approach & tradeoffs

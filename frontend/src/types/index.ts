// ==============================================
// Centralized Type Definitions
// ==============================================

// ==== Core Entities ====

export interface User {
    id: string
    email: string
    name: string
    role: 'user' | 'admin'
}

export interface Session {
    id: string
    user_id: string
    created_at: string
    metadata: SessionMetadata
    is_deleted?: boolean
}

export interface SessionMetadata {
    title?: string
    model?: string
    provider?: string
}

export interface Message {
    id?: string
    session_id?: string
    role: 'user' | 'assistant' | 'system'
    content: string
    created_at?: string
}

export interface FileDocument {
    id: string
    user_id: string
    filename: string
    content_type: string
    size_bytes: number
    status: 'processing' | 'ready' | 'error'
    chunk_count: number
    error_message?: string | null
    created_at: string
}

// ==== LLM Models ====

export interface LLMModel {
    model: string        // model_id
    name: string         // display_name
    is_active: boolean
}

export interface Provider {
    provider: string
    provider_name: string
    models: LLMModel[]
}

// ==== API Responses ====

export interface AuthResponse {
    access_token: string
    token_type: string
    user: User
}

export interface SessionsListResponse {
    sessions: Session[]
}

export interface SessionWithMessages extends Session {
    messages: Message[]
}

export interface FileListResponse {
    files: FileDocument[]
    total: number
}

export interface ModelsListResponse {
    providers: Provider[]
}

export interface PreferenceResponse {
    provider: string
    model: string
}

// ==== API Errors ====

export interface ApiError {
    detail: string
    status?: number
}

// ==== Component Props ====

export type ViewType = 'chat' | 'documents'

export type ToolType = 'none' | 'websearch' | 'knowledge'

export interface ToolDefinition {
    id: ToolType
    label: string
    icon: React.ComponentType<{ className?: string }> | null
    description?: string
}

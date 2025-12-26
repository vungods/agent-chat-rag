// Types for the app

export interface Session {
    id: string
    created_at: string
    metadata: Record<string, unknown>
}

export interface Message {
    id?: string
    role: 'user' | 'assistant'
    content: string
    created_at?: string
}

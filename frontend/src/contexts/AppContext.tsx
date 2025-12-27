import { createContext, useContext, useState } from 'react'
import type { ReactNode } from 'react'
import type { Session, Message } from '../types'

// Re-export types for convenience
export type { Session, Message }

// View types
export type ViewType = 'chat' | 'documents'

interface AppContextType {
    // Navigation
    currentView: ViewType
    setCurrentView: (view: ViewType) => void

    // Sessions
    sessions: Session[]
    setSessions: (sessions: Session[]) => void
    currentSessionId: string | null
    setCurrentSessionId: (id: string | null) => void

    // Messages
    messages: Message[]
    setMessages: (messages: Message[]) => void
    addMessage: (message: Message) => void

    // LLM Config
    provider: string
    setProvider: (provider: string) => void
    model: string
    setModel: (model: string) => void

    // Streaming
    streamingContent: string
    setStreamingContent: (content: string) => void
}

const AppContext = createContext<AppContextType | null>(null)

export function AppProvider({ children }: { children: ReactNode }) {
    // Navigation
    const [currentView, setCurrentView] = useState<ViewType>('chat')

    // Sessions
    const [sessions, setSessions] = useState<Session[]>([])
    const [currentSessionId, setCurrentSessionId] = useState<string | null>(null)

    // Messages
    const [messages, setMessages] = useState<Message[]>([])
    const addMessage = (message: Message) => {
        setMessages(prev => [...prev, message])
    }

    // LLM Config
    const [provider, setProvider] = useState('openai')
    const [model, setModel] = useState('gpt-4o-mini')

    // Streaming
    const [streamingContent, setStreamingContent] = useState('')

    return (
        <AppContext.Provider value={{
            currentView, setCurrentView,
            sessions, setSessions,
            currentSessionId, setCurrentSessionId,
            messages, setMessages, addMessage,
            provider, setProvider,
            model, setModel,
            streamingContent, setStreamingContent,
        }}>
            {children}
        </AppContext.Provider>
    )
}

export function useApp() {
    const context = useContext(AppContext)
    if (!context) {
        throw new Error('useApp must be used within AppProvider')
    }
    return context
}

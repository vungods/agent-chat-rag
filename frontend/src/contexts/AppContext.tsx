import { createContext, useContext, useState, useEffect, useCallback } from 'react'
import type { ReactNode } from 'react'
import type { Session, Message } from '../types'
import { useAuth } from './AuthContext'

const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

// Re-export types for convenience
export type { Session, Message }

// View types
export type ViewType = 'chat' | 'documents'

// Model types
export interface ModelInfo {
    model: string
    name: string
    is_active: boolean
}

export interface ProviderModels {
    provider: string
    provider_name: string
    models: ModelInfo[]
}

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

    // Models from API
    availableProviders: ProviderModels[]
    loadingModels: boolean
    loadingPreference: boolean

    // Streaming
    streamingContent: string
    setStreamingContent: (content: string) => void
}

const AppContext = createContext<AppContextType | null>(null)

// localStorage keys
const PREF_PROVIDER_KEY = 'llm_provider'
const PREF_MODEL_KEY = 'llm_model'

export function AppProvider({ children }: { children: ReactNode }) {
    const { token } = useAuth()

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

    // LLM Config - load from localStorage initially
    const [provider, setProviderState] = useState(() =>
        localStorage.getItem(PREF_PROVIDER_KEY) || 'openai'
    )
    const [model, setModelState] = useState(() =>
        localStorage.getItem(PREF_MODEL_KEY) || 'gpt-4o-2024-11-20'
    )

    // Models from API
    const [availableProviders, setAvailableProviders] = useState<ProviderModels[]>([])
    const [loadingModels, setLoadingModels] = useState(true)

    // Streaming
    const [streamingContent, setStreamingContent] = useState('')

    // Preference loading state
    const [loadingPreference, setLoadingPreference] = useState(true)

    // Fetch models from API
    useEffect(() => {
        async function fetchModels() {
            try {
                const res = await fetch(`${API_BASE}/api/models`)
                if (res.ok) {
                    const data = await res.json()
                    setAvailableProviders(data.providers || [])
                }
            } catch (err) {
                console.error('Failed to fetch models:', err)
            } finally {
                setLoadingModels(false)
            }
        }
        fetchModels()
    }, [])

    // Fetch user preference from API
    useEffect(() => {
        async function fetchPreference() {
            if (!token) {
                setLoadingPreference(false)
                return
            }
            try {
                setLoadingPreference(true)
                const res = await fetch(`${API_BASE}/api/models/preference`, {
                    headers: { Authorization: `Bearer ${token}` }
                })
                if (res.ok) {
                    const data = await res.json()
                    setProviderState(data.provider)
                    setModelState(data.model)
                    // Also update localStorage
                    localStorage.setItem(PREF_PROVIDER_KEY, data.provider)
                    localStorage.setItem(PREF_MODEL_KEY, data.model)
                }
            } catch (err) {
                console.error('Failed to fetch preference:', err)
            } finally {
                setLoadingPreference(false)
            }
        }
        fetchPreference()
    }, [token])

    // Wrapper to save preference when changed
    const savePreference = useCallback(async (newProvider: string, newModel: string) => {
        if (!token) return
        try {
            await fetch(`${API_BASE}/api/models/preference`, {
                method: 'PUT',
                headers: {
                    'Content-Type': 'application/json',
                    Authorization: `Bearer ${token}`,
                },
                body: JSON.stringify({ provider: newProvider, model_id: newModel }),
            })
        } catch (err) {
            console.error('Failed to save preference:', err)
        }
    }, [token])

    const setProvider = useCallback((newProvider: string) => {
        setProviderState(newProvider)
        localStorage.setItem(PREF_PROVIDER_KEY, newProvider)
        // Find first model for this provider
        const providerData = availableProviders.find(p => p.provider === newProvider)
        if (providerData && providerData.models.length > 0) {
            const firstModel = providerData.models[0].model
            setModelState(firstModel)
            localStorage.setItem(PREF_MODEL_KEY, firstModel)
            savePreference(newProvider, firstModel)
        }
    }, [availableProviders, savePreference])

    const setModel = useCallback((newModel: string) => {
        setModelState(newModel)
        localStorage.setItem(PREF_MODEL_KEY, newModel)
        savePreference(provider, newModel)
    }, [provider, savePreference])

    return (
        <AppContext.Provider value={{
            currentView, setCurrentView,
            sessions, setSessions,
            currentSessionId, setCurrentSessionId,
            messages, setMessages, addMessage,
            provider, setProvider,
            model, setModel,
            availableProviders,
            loadingModels,
            loadingPreference,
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

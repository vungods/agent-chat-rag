import { createContext, useContext, useState, useEffect, useCallback, type ReactNode } from 'react'
import { config } from '../config'

interface User {
    id: string
    email: string
    name: string
    role: string
}

interface AuthContextType {
    user: User | null
    token: string | null
    isLoading: boolean
    login: (email: string, password: string) => Promise<void>
    register: (email: string, password: string, name?: string) => Promise<void>
    logout: () => void
}

const AuthContext = createContext<AuthContextType | null>(null)

const TOKEN_KEY = 'auth_token'
const USER_KEY = 'auth_user'

export function AuthProvider({ children }: { children: ReactNode }) {
    const [user, setUser] = useState<User | null>(null)
    const [token, setToken] = useState<string | null>(null)
    const [isLoading, setIsLoading] = useState(true)

    // Load saved auth on mount
    useEffect(() => {
        const savedToken = localStorage.getItem(TOKEN_KEY)
        const savedUser = localStorage.getItem(USER_KEY)

        if (savedToken && savedUser) {
            setToken(savedToken)
            setUser(JSON.parse(savedUser))
        }
        setIsLoading(false)
    }, [])

    // Save auth to storage
    const saveAuth = (newToken: string, newUser: User) => {
        localStorage.setItem(TOKEN_KEY, newToken)
        localStorage.setItem(USER_KEY, JSON.stringify(newUser))
        setToken(newToken)
        setUser(newUser)
    }

    const login = useCallback(async (email: string, password: string) => {
        const res = await fetch(`${config.apiUrl}/auth/login`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ email, password }),
        })

        if (!res.ok) {
            const err = await res.json()
            throw new Error(err.detail || 'Login failed')
        }

        const data = await res.json()
        saveAuth(data.access_token, data.user)
    }, [])

    const register = useCallback(async (email: string, password: string, name?: string) => {
        const res = await fetch(`${config.apiUrl}/auth/register`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ email, password, name: name || '' }),
        })

        if (!res.ok) {
            const err = await res.json()
            throw new Error(err.detail || 'Registration failed')
        }

        const data = await res.json()
        saveAuth(data.access_token, data.user)
    }, [])

    const logout = useCallback(() => {
        localStorage.removeItem(TOKEN_KEY)
        localStorage.removeItem(USER_KEY)
        setToken(null)
        setUser(null)
    }, [])

    return (
        <AuthContext.Provider value={{ user, token, isLoading, login, register, logout }}>
            {children}
        </AuthContext.Provider>
    )
}

export function useAuth() {
    const context = useContext(AuthContext)
    if (!context) {
        throw new Error('useAuth must be used within AuthProvider')
    }
    return context
}

// Helper to get auth header for API calls
export function getAuthHeader(token: string | null): Record<string, string> {
    return token ? { Authorization: `Bearer ${token}` } : {}
}

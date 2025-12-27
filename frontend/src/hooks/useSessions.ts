import { useState, useEffect, useCallback } from 'react'
import { useApp } from '../contexts/AppContext'
import { useAuth, getAuthHeader } from '../contexts/AuthContext'
import type { Session } from '../types'
import { config } from '../config'

export function useSessions() {
    const { sessions, setSessions, currentSessionId, setCurrentSessionId, setMessages } = useApp()
    const { token } = useAuth()
    const [loading, setLoading] = useState(true)

    // Fetch all sessions
    const fetchSessions = useCallback(async () => {
        if (!token) return

        try {
            const res = await fetch(`${config.apiUrl}/sessions`, {
                headers: getAuthHeader(token),
            })
            if (!res.ok) throw new Error('Failed to fetch sessions')
            const data = await res.json()
            setSessions(data)
        } catch (err) {
            console.error('Failed to fetch sessions:', err)
        } finally {
            setLoading(false)
        }
    }, [token, setSessions])

    // Fetch session with messages
    const fetchSession = useCallback(async (id: string) => {
        if (!token) return
        if (id === currentSessionId) return

        setMessages([])
        setCurrentSessionId(id)

        try {
            const res = await fetch(`${config.apiUrl}/sessions/${id}`, {
                headers: getAuthHeader(token),
            })
            if (!res.ok) throw new Error('Failed to fetch session')
            const data = await res.json()
            setMessages(data.messages || [])
        } catch (err) {
            console.error('Failed to fetch session:', err)
        }
    }, [token, currentSessionId, setMessages, setCurrentSessionId])

    // Create new session
    const createSession = useCallback(async () => {
        if (!token) return

        try {
            const res = await fetch(`${config.apiUrl}/sessions`, {
                method: 'POST',
                headers: getAuthHeader(token),
            })
            if (!res.ok) throw new Error('Failed to create session')
            const newSession: Session = await res.json()
            setSessions([newSession, ...sessions])
            setCurrentSessionId(newSession.id)
            setMessages([])
            return newSession
        } catch (err) {
            console.error('Failed to create session:', err)
        }
    }, [token, sessions, setSessions, setCurrentSessionId, setMessages])

    // Delete session
    const deleteSession = useCallback(async (id: string) => {
        if (!token) return

        try {
            const res = await fetch(`${config.apiUrl}/sessions/${id}`, {
                method: 'DELETE',
                headers: getAuthHeader(token),
            })
            if (!res.ok) throw new Error('Failed to delete session')
            setSessions(sessions.filter(s => s.id !== id))
            if (currentSessionId === id) {
                setCurrentSessionId(null)
                setMessages([])
            }
        } catch (err) {
            console.error('Failed to delete session:', err)
        }
    }, [token, sessions, setSessions, currentSessionId, setCurrentSessionId, setMessages])

    // Clone session
    const cloneSession = useCallback(async (id: string) => {
        if (!token) return

        try {
            const res = await fetch(`${config.apiUrl}/sessions/${id}/clone`, {
                method: 'POST',
                headers: getAuthHeader(token),
            })
            if (!res.ok) throw new Error('Failed to clone session')
            const cloned: Session = await res.json()
            setSessions([cloned, ...sessions])
            return cloned
        } catch (err) {
            console.error('Failed to clone session:', err)
        }
    }, [token, sessions, setSessions])

    // Load sessions on mount and when token changes
    useEffect(() => {
        if (token) {
            fetchSessions()
        }
    }, [token, fetchSessions])

    return {
        sessions,
        loading,
        currentSessionId,
        fetchSession,
        createSession,
        deleteSession,
        cloneSession,
        refresh: fetchSessions,
    }
}

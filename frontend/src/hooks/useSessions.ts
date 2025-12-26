import { useState, useEffect, useCallback } from 'react'
import { useApp } from '../contexts/AppContext'
import type { Session } from '../types'
import { config } from '../config'

export function useSessions() {
    const { sessions, setSessions, currentSessionId, setCurrentSessionId, setMessages } = useApp()
    const [loading, setLoading] = useState(true)

    // Fetch all sessions
    const fetchSessions = useCallback(async () => {
        try {
            const res = await fetch(`${config.apiUrl}/sessions`)
            const data = await res.json()
            setSessions(data)
        } catch (err) {
            console.error('Failed to fetch sessions:', err)
        } finally {
            setLoading(false)
        }
    }, [setSessions])

    // Fetch session with messages
    const fetchSession = useCallback(async (id: string) => {
        // Skip if already viewing this session
        if (id === currentSessionId) return

        // Clear current messages immediately for instant feedback
        setMessages([])
        setCurrentSessionId(id)

        try {
            const res = await fetch(`${config.apiUrl}/sessions/${id}`)
            const data = await res.json()
            setMessages(data.messages || [])
        } catch (err) {
            console.error('Failed to fetch session:', err)
        }
    }, [currentSessionId, setMessages, setCurrentSessionId])

    // Create new session
    const createSession = useCallback(async () => {
        try {
            const res = await fetch(`${config.apiUrl}/sessions`, { method: 'POST' })
            const newSession: Session = await res.json()
            setSessions([newSession, ...sessions])
            setCurrentSessionId(newSession.id)
            setMessages([])
            return newSession
        } catch (err) {
            console.error('Failed to create session:', err)
        }
    }, [sessions, setSessions, setCurrentSessionId, setMessages])

    // Delete session
    const deleteSession = useCallback(async (id: string) => {
        try {
            await fetch(`${config.apiUrl}/sessions/${id}`, { method: 'DELETE' })
            setSessions(sessions.filter(s => s.id !== id))
            if (currentSessionId === id) {
                setCurrentSessionId(null)
                setMessages([])
            }
        } catch (err) {
            console.error('Failed to delete session:', err)
        }
    }, [sessions, setSessions, currentSessionId, setCurrentSessionId, setMessages])

    // Clone session
    const cloneSession = useCallback(async (id: string) => {
        try {
            const res = await fetch(`${config.apiUrl}/sessions/${id}/clone`, { method: 'POST' })
            const cloned: Session = await res.json()
            setSessions([cloned, ...sessions])
            return cloned
        } catch (err) {
            console.error('Failed to clone session:', err)
        }
    }, [sessions, setSessions])

    // Load sessions on mount
    useEffect(() => {
        fetchSessions()
    }, [fetchSessions])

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

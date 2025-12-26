import { useRef, useEffect, useCallback } from 'react'
import { useApp } from '../contexts/AppContext'
import { config } from '../config'

export function useChat(sessionId: string | null) {
    const {
        messages,
        addMessage,
        provider,
        model,
        streamingContent,
        setStreamingContent,
    } = useApp()

    const wsRef = useRef<WebSocket | null>(null)
    const streamingRef = useRef('')

    // Use refs for callbacks to avoid useEffect re-runs
    const addMessageRef = useRef(addMessage)
    const setStreamingContentRef = useRef(setStreamingContent)

    // Keep refs updated
    useEffect(() => {
        addMessageRef.current = addMessage
        setStreamingContentRef.current = setStreamingContent
    }, [addMessage, setStreamingContent])

    // Connect to WebSocket when sessionId changes ONLY
    useEffect(() => {
        if (!sessionId) return

        console.log(`[WebSocket] Connecting to session: ${sessionId}`)
        const ws = new WebSocket(`${config.wsUrl}/chat/${sessionId}`)
        wsRef.current = ws

        ws.onopen = () => {
            console.log('[WebSocket] Connected')
        }

        ws.onmessage = (event) => {
            const data = JSON.parse(event.data)

            if (data.type === 'chunk') {
                streamingRef.current += data.content
                setStreamingContentRef.current(streamingRef.current)
            }

            if (data.type === 'done') {
                // Add complete message to history
                addMessageRef.current({
                    role: 'assistant',
                    content: streamingRef.current,
                })
                // Reset streaming
                streamingRef.current = ''
                setStreamingContentRef.current('')
            }

            if (data.type === 'error') {
                console.error('[WebSocket] Chat error:', data.message)
                streamingRef.current = ''
                setStreamingContentRef.current('')
            }
        }

        ws.onerror = (error) => {
            console.error('[WebSocket] Error:', error)
        }

        ws.onclose = (event) => {
            console.log(`[WebSocket] Disconnected: ${event.code}`)
        }

        return () => {
            console.log('[WebSocket] Cleaning up...')
            ws.close()
        }
    }, [sessionId])  // Only reconnect when sessionId changes!

    // Send message
    const sendMessage = useCallback((content: string) => {
        if (!wsRef.current || wsRef.current.readyState !== WebSocket.OPEN) {
            console.error('[WebSocket] Not connected')
            return
        }

        // Add user message immediately
        addMessage({ role: 'user', content })

        // Send to server
        wsRef.current.send(JSON.stringify({
            content,
            provider,
            model,
        }))
    }, [provider, model, addMessage])

    return {
        messages,
        streamingContent,
        sendMessage,
        isConnected: wsRef.current?.readyState === WebSocket.OPEN,
    }
}

import { useRef, useEffect, useCallback, useState } from 'react'
import { useApp } from '../contexts/AppContext'
import { config } from '../config'
import type { ToolType } from '../components/InputBar'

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
    const [isSending, setIsSending] = useState(false)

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
                setIsSending(false)
            }

            if (data.type === 'error') {
                console.error('[WebSocket] Chat error:', data.message)
                streamingRef.current = ''
                setStreamingContentRef.current('')
                setIsSending(false)
            }
        }

        ws.onerror = (error) => {
            console.error('[WebSocket] Error:', error)
            setIsSending(false)
        }

        ws.onclose = (event) => {
            console.log(`[WebSocket] Disconnected: ${event.code}`)
            setIsSending(false)
        }

        return () => {
            console.log('[WebSocket] Cleaning up...')
            ws.close()
        }
    }, [sessionId])

    // Send message with optional tool selection
    const sendMessage = useCallback((content: string, tool?: ToolType) => {
        if (!wsRef.current || wsRef.current.readyState !== WebSocket.OPEN) {
            console.error('[WebSocket] Not connected')
            return
        }

        if (isSending) {
            console.warn('[WebSocket] Already sending a message')
            return
        }

        setIsSending(true)

        // Add user message immediately for instant feedback
        addMessage({
            role: 'user',
            content,
            id: `temp-${Date.now()}`,
        })

        // Send to server with tool selection
        wsRef.current.send(JSON.stringify({
            content,
            provider,
            model,
            tool: tool || 'none',  // none | websearch | knowledge
        }))

        console.log(`[WebSocket] Sent message with tool: ${tool || 'none'}`)
    }, [provider, model, addMessage, isSending])

    return {
        messages,
        streamingContent,
        sendMessage,
        isSending,
        isConnected: wsRef.current?.readyState === WebSocket.OPEN,
    }
}

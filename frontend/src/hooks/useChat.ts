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

    // Connect to WebSocket when sessionId changes
    useEffect(() => {
        if (!sessionId) return

        const ws = new WebSocket(`${config.wsUrl}/chat/${sessionId}`)
        wsRef.current = ws

        ws.onopen = () => {
            console.log('WebSocket connected')
        }

        ws.onmessage = (event) => {
            const data = JSON.parse(event.data)

            if (data.type === 'chunk') {
                streamingRef.current += data.content
                setStreamingContent(streamingRef.current)
            }

            if (data.type === 'done') {
                // Add complete message to history
                addMessage({
                    role: 'assistant',
                    content: streamingRef.current,
                })
                // Reset streaming
                streamingRef.current = ''
                setStreamingContent('')
            }

            if (data.type === 'error') {
                console.error('Chat error:', data.message)
                streamingRef.current = ''
                setStreamingContent('')
            }
        }

        ws.onclose = () => {
            console.log('WebSocket disconnected')
        }

        return () => {
            ws.close()
        }
    }, [sessionId, addMessage, setStreamingContent])

    // Send message
    const sendMessage = useCallback((content: string) => {
        if (!wsRef.current || wsRef.current.readyState !== WebSocket.OPEN) {
            console.error('WebSocket not connected')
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

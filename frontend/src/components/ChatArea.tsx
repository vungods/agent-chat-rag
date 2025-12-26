import { useRef, useEffect } from 'react'
import { useChat } from '../hooks/useChat'
import { useApp } from '../contexts/AppContext'
import type { Message } from '../types'
import { InputBar } from './InputBar'
import { UserIcon, SparklesIcon } from '@heroicons/react/24/solid'

interface ChatAreaProps {
    sessionId: string | null
}

function MessageBubble({ message }: { message: Message }) {
    const isUser = message.role === 'user'

    return (
        <div className={`flex gap-3 ${isUser ? 'flex-row-reverse' : ''}`}>
            {/* Avatar */}
            <div className={`
        w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0
        ${isUser ? 'bg-blue-600' : 'bg-green-600'}
      `}>
                {isUser ? (
                    <UserIcon className="w-5 h-5 text-white" />
                ) : (
                    <SparklesIcon className="w-5 h-5 text-white" />
                )}
            </div>

            {/* Content */}
            <div className={`
        max-w-[80%] rounded-2xl px-4 py-2
        ${isUser
                    ? 'bg-blue-600 text-white rounded-tr-sm'
                    : 'bg-gray-700 text-gray-100 rounded-tl-sm'}
      `}>
                <p className="whitespace-pre-wrap">{message.content}</p>
            </div>
        </div>
    )
}

function StreamingMessage({ content }: { content: string }) {
    return (
        <div className="flex gap-3">
            <div className="w-8 h-8 rounded-full bg-green-600 flex items-center justify-center flex-shrink-0">
                <SparklesIcon className="w-5 h-5 text-white" />
            </div>
            <div className="max-w-[80%] rounded-2xl rounded-tl-sm px-4 py-2 bg-gray-700 text-gray-100">
                <p className="whitespace-pre-wrap">{content}</p>
                <span className="inline-block w-2 h-4 bg-gray-400 animate-pulse ml-1" />
            </div>
        </div>
    )
}

export function ChatArea({ sessionId }: ChatAreaProps) {
    const { messages, streamingContent, sendMessage } = useChat(sessionId)
    const { currentSessionId } = useApp()
    const messagesEndRef = useRef<HTMLDivElement>(null)

    // Auto-scroll to bottom
    useEffect(() => {
        messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
    }, [messages, streamingContent])

    if (!currentSessionId) {
        return (
            <div className="flex-1 flex items-center justify-center bg-gray-900">
                <div className="text-center text-gray-400">
                    <SparklesIcon className="w-16 h-16 mx-auto mb-4 text-gray-600" />
                    <h2 className="text-xl font-semibold mb-2">Welcome to AI Chat</h2>
                    <p>Select a session or create a new one to start chatting</p>
                </div>
            </div>
        )
    }

    return (
        <div className="flex-1 flex flex-col bg-gray-900">
            {/* Messages */}
            <div className="flex-1 overflow-y-auto p-4 space-y-4">
                {messages.map((msg, idx) => (
                    <MessageBubble key={msg.id || idx} message={msg} />
                ))}

                {streamingContent && (
                    <StreamingMessage content={streamingContent} />
                )}

                <div ref={messagesEndRef} />
            </div>

            {/* Input */}
            <InputBar onSend={sendMessage} disabled={!sessionId} />
        </div>
    )
}

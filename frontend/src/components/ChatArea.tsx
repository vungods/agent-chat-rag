import { useRef, useEffect, memo, useState } from 'react'
import { useChat } from '../hooks/useChat'
import { useApp } from '../contexts/AppContext'
import type { Message } from '../types'
import { InputBar } from './InputBar'
import { UserIcon, SparklesIcon } from '@heroicons/react/24/solid'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import { Prism as SyntaxHighlighter } from 'react-syntax-highlighter'
import { oneDark } from 'react-syntax-highlighter/dist/esm/styles/prism'

interface ChatAreaProps {
    sessionId: string | null
}

// Markdown renderer with code highlighting
const MarkdownContent = memo(({ content }: { content: string }) => (
    <ReactMarkdown
        remarkPlugins={[remarkGfm]}
        components={{
            code({ className, children, ...props }) {
                const match = /language-(\w+)/.exec(className || '')
                const isInline = !match && !className
                return isInline ? (
                    <code className="bg-gray-800 px-1.5 py-0.5 rounded text-sm font-mono text-pink-400" {...props}>
                        {children}
                    </code>
                ) : (
                    <SyntaxHighlighter
                        style={oneDark}
                        language={match?.[1] || 'text'}
                        PreTag="div"
                        className="rounded-lg my-2 text-sm"
                    >
                        {String(children).replace(/\n$/, '')}
                    </SyntaxHighlighter>
                )
            },
            p: ({ children }) => <p className="mb-2 last:mb-0">{children}</p>,
            ul: ({ children }) => <ul className="list-disc list-inside mb-2 space-y-1">{children}</ul>,
            ol: ({ children }) => <ol className="list-decimal list-inside mb-2 space-y-1">{children}</ol>,
            li: ({ children }) => <li className="ml-2">{children}</li>,
            a: ({ href, children }) => (
                <a href={href} target="_blank" rel="noopener noreferrer" className="text-blue-400 hover:underline">
                    {children}
                </a>
            ),
            blockquote: ({ children }) => (
                <blockquote className="border-l-4 border-gray-500 pl-4 my-2 italic text-gray-300">
                    {children}
                </blockquote>
            ),
            h1: ({ children }) => <h1 className="text-xl font-bold mb-2 mt-4">{children}</h1>,
            h2: ({ children }) => <h2 className="text-lg font-bold mb-2 mt-3">{children}</h2>,
            h3: ({ children }) => <h3 className="text-base font-bold mb-2 mt-2">{children}</h3>,
        }}
    >
        {content}
    </ReactMarkdown>
))
MarkdownContent.displayName = 'MarkdownContent'

function MessageBubble({ message }: { message: Message }) {
    const isUser = message.role === 'user'

    return (
        <div className={`flex gap-3 ${isUser ? 'flex-row-reverse' : ''} animate-fadeIn`}>
            {/* Avatar */}
            <div className={`
                w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0 shadow-lg
                ${isUser
                    ? 'bg-gradient-to-br from-blue-500 to-blue-700'
                    : 'bg-gradient-to-br from-emerald-500 to-emerald-700'}
            `}>
                {isUser ? (
                    <UserIcon className="w-4 h-4 text-white" />
                ) : (
                    <SparklesIcon className="w-4 h-4 text-white" />
                )}
            </div>

            {/* Content */}
            <div className={`
                max-w-[85%] sm:max-w-[75%] lg:max-w-[65%] rounded-2xl px-4 py-3 shadow-md
                ${isUser
                    ? 'bg-gradient-to-r from-blue-600 to-blue-700 text-white rounded-tr-md'
                    : 'bg-gray-800/80 backdrop-blur-sm text-gray-100 rounded-tl-md border border-gray-700/50'}
            `}>
                {isUser ? (
                    <p className="whitespace-pre-wrap break-words">{message.content}</p>
                ) : (
                    <div className="prose prose-invert prose-sm max-w-none break-words">
                        <MarkdownContent content={message.content} />
                    </div>
                )}
            </div>
        </div>
    )
}

function StreamingMessage({ content }: { content: string }) {
    return (
        <div className="flex gap-3 animate-fadeIn">
            <div className="w-8 h-8 rounded-full bg-gradient-to-br from-emerald-500 to-emerald-700 flex items-center justify-center flex-shrink-0 shadow-lg">
                <SparklesIcon className="w-4 h-4 text-white animate-pulse" />
            </div>
            <div className="max-w-[85%] sm:max-w-[75%] lg:max-w-[65%] rounded-2xl rounded-tl-md px-4 py-3 bg-gray-800/80 backdrop-blur-sm text-gray-100 border border-gray-700/50 shadow-md">
                <div className="prose prose-invert prose-sm max-w-none break-words">
                    <MarkdownContent content={content} />
                </div>
                <span className="inline-block w-2 h-5 bg-emerald-400 rounded-sm animate-blink ml-0.5 -mb-1" />
            </div>
        </div>
    )
}

function EmptyState() {
    return (
        <div className="flex-1 flex items-center justify-center">
            <div className="text-center max-w-md px-4">
                <div className="w-16 h-16 mx-auto mb-4 rounded-2xl bg-gradient-to-br from-emerald-500 to-blue-600 flex items-center justify-center shadow-lg">
                    <SparklesIcon className="w-8 h-8 text-white" />
                </div>
                <h2 className="text-xl font-bold mb-2 text-white">
                    Welcome to AI Chat
                </h2>
                <p className="text-gray-400 text-sm">
                    Start a conversation with powerful AI models.
                </p>
            </div>
        </div>
    )
}

export function ChatArea({ sessionId }: ChatAreaProps) {
    const { messages, streamingContent, sendMessage, isSending } = useChat(sessionId)
    const { currentSessionId } = useApp()
    const containerRef = useRef<HTMLDivElement>(null)
    const [isAtBottom, setIsAtBottom] = useState(true)

    // Check if user is at bottom of scroll
    const handleScroll = () => {
        if (!containerRef.current) return
        const { scrollTop, scrollHeight, clientHeight } = containerRef.current
        // Consider "at bottom" if within 100px of bottom
        setIsAtBottom(scrollHeight - scrollTop - clientHeight < 100)
    }

    // Auto-scroll only when user is at bottom or new message arrives
    useEffect(() => {
        if (isAtBottom && containerRef.current) {
            containerRef.current.scrollTop = containerRef.current.scrollHeight
        }
    }, [messages, streamingContent, isAtBottom])

    // Scroll to bottom when session changes
    useEffect(() => {
        if (containerRef.current) {
            containerRef.current.scrollTop = containerRef.current.scrollHeight
            setIsAtBottom(true)
        }
    }, [currentSessionId])

    if (!currentSessionId) {
        return (
            <div className="flex-1 flex flex-col bg-gradient-to-b from-gray-900 to-gray-950 overflow-hidden">
                <EmptyState />
            </div>
        )
    }

    return (
        <div className="flex-1 flex flex-col bg-gradient-to-b from-gray-900 to-gray-950 overflow-hidden min-h-0">
            {/* Messages Container - fixed height, scrollable */}
            <div
                ref={containerRef}
                onScroll={handleScroll}
                className="flex-1 overflow-y-auto p-4 space-y-4 min-h-0"
                style={{ overscrollBehavior: 'contain' }}
            >
                {messages.length === 0 && !streamingContent && (
                    <div className="text-center text-gray-500 py-8">
                        <p>No messages yet. Start the conversation!</p>
                    </div>
                )}

                {messages.map((msg, idx) => (
                    <MessageBubble key={msg.id || idx} message={msg} />
                ))}

                {streamingContent && (
                    <StreamingMessage content={streamingContent} />
                )}
            </div>

            {/* Scroll to bottom button */}
            {!isAtBottom && (messages.length > 3 || streamingContent) && (
                <button
                    onClick={() => {
                        if (containerRef.current) {
                            containerRef.current.scrollTop = containerRef.current.scrollHeight
                            setIsAtBottom(true)
                        }
                    }}
                    className="absolute bottom-28 right-6 p-2 bg-gray-700 hover:bg-gray-600 rounded-full shadow-lg transition-all"
                >
                    <svg className="w-5 h-5 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 14l-7 7m0 0l-7-7m7 7V3" />
                    </svg>
                </button>
            )}

            {/* Input - fixed at bottom */}
            <div className="flex-shrink-0 border-t border-gray-800 bg-gray-900/80 backdrop-blur-sm">
                <InputBar onSend={sendMessage} disabled={!sessionId || isSending} />
            </div>
        </div>
    )
}

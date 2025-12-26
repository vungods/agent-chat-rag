import { useState, useRef, useEffect } from 'react'
import type { KeyboardEvent } from 'react'
import { PaperAirplaneIcon } from '@heroicons/react/24/solid'

interface InputBarProps {
    onSend: (content: string) => void
    disabled?: boolean
}

export function InputBar({ onSend, disabled }: InputBarProps) {
    const [input, setInput] = useState('')
    const textareaRef = useRef<HTMLTextAreaElement>(null)

    // Auto-resize textarea
    useEffect(() => {
        const textarea = textareaRef.current
        if (textarea) {
            textarea.style.height = 'auto'
            textarea.style.height = `${Math.min(textarea.scrollHeight, 200)}px`
        }
    }, [input])

    const handleSend = () => {
        if (!input.trim() || disabled) return
        onSend(input.trim())
        setInput('')
        // Reset textarea height
        if (textareaRef.current) {
            textareaRef.current.style.height = 'auto'
        }
    }

    const handleKeyDown = (e: KeyboardEvent<HTMLTextAreaElement>) => {
        // Enter to send, Shift+Enter for new line
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault()
            handleSend()
        }
        // Cmd/Ctrl + Enter also sends
        if (e.key === 'Enter' && (e.metaKey || e.ctrlKey)) {
            e.preventDefault()
            handleSend()
        }
    }

    const charCount = input.length
    const isNearLimit = charCount > 4000

    return (
        <div className="p-4 md:px-6">
            <div className="flex items-end gap-3 max-w-4xl mx-auto">
                <div className="flex-1 relative">
                    <textarea
                        ref={textareaRef}
                        value={input}
                        onChange={(e) => setInput(e.target.value)}
                        onKeyDown={handleKeyDown}
                        placeholder={disabled ? "Waiting for response..." : "Type a message..."}
                        disabled={disabled}
                        rows={1}
                        className={`
                            w-full resize-none rounded-2xl px-4 py-3 pr-12
                            bg-gray-800 border border-gray-700/50
                            text-white placeholder-gray-500
                            focus:outline-none focus:ring-2 focus:ring-blue-500/50 focus:border-blue-500/50
                            disabled:opacity-50 disabled:cursor-not-allowed
                            transition-all duration-200
                        `}
                    />

                    {/* Character count */}
                    {charCount > 100 && (
                        <span className={`
                            absolute bottom-2 right-3 text-xs
                            ${isNearLimit ? 'text-orange-400' : 'text-gray-500'}
                        `}>
                            {charCount.toLocaleString()}
                        </span>
                    )}
                </div>

                <button
                    onClick={handleSend}
                    disabled={disabled || !input.trim()}
                    className={`
                        p-3 rounded-xl transition-all duration-200
                        ${disabled || !input.trim()
                            ? 'bg-gray-700 text-gray-500 cursor-not-allowed'
                            : 'bg-gradient-to-r from-blue-600 to-blue-700 hover:from-blue-500 hover:to-blue-600 text-white shadow-lg hover:shadow-blue-500/25'}
                    `}
                >
                    <PaperAirplaneIcon className="w-5 h-5" />
                </button>
            </div>

            {/* Hint */}
            <p className="text-center text-xs text-gray-600 mt-2">
                Press Enter to send · Shift+Enter for new line
            </p>
        </div>
    )
}

import { useState, useRef, useEffect } from 'react'
import type { KeyboardEvent } from 'react'
import { PaperAirplaneIcon, GlobeAltIcon, BookOpenIcon } from '@heroicons/react/24/solid'

export type ToolType = 'none' | 'websearch' | 'knowledge'

interface InputBarProps {
    onSend: (content: string, tool?: ToolType) => void
    disabled?: boolean
}

const TOOLS = [
    { id: 'none' as ToolType, label: 'No Tool', icon: null },
    { id: 'websearch' as ToolType, label: 'Web Search', icon: GlobeAltIcon },
    { id: 'knowledge' as ToolType, label: 'Knowledge Base', icon: BookOpenIcon },
]

export function InputBar({ onSend, disabled }: InputBarProps) {
    const [input, setInput] = useState('')
    const [selectedTool, setSelectedTool] = useState<ToolType>('none')
    const textareaRef = useRef<HTMLTextAreaElement>(null)

    // Auto-resize textarea - grows upward without scroll
    useEffect(() => {
        const textarea = textareaRef.current
        if (textarea) {
            textarea.style.height = 'auto'
            // Allow growth up to 300px
            const newHeight = Math.min(textarea.scrollHeight, 300)
            textarea.style.height = `${newHeight}px`
        }
    }, [input])

    const handleSend = () => {
        if (!input.trim() || disabled) return
        onSend(input.trim(), selectedTool)
        setInput('')
        if (textareaRef.current) {
            textareaRef.current.style.height = 'auto'
        }
    }

    const handleKeyDown = (e: KeyboardEvent<HTMLTextAreaElement>) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault()
            handleSend()
        }
    }

    const selectedToolData = TOOLS.find(t => t.id === selectedTool)

    return (
        <div className="p-4 md:px-6">
            <div className="max-w-4xl mx-auto">
                {/* Main input container - rounded box with textarea and buttons */}
                <div className="relative bg-gray-800 rounded-2xl border border-gray-700/50 overflow-hidden">
                    {/* Textarea - no internal scroll, expands upward */}
                    <textarea
                        ref={textareaRef}
                        value={input}
                        onChange={(e) => setInput(e.target.value)}
                        onKeyDown={handleKeyDown}
                        placeholder={disabled ? "Waiting for response..." : "Type a message..."}
                        disabled={disabled}
                        rows={1}
                        className={`
                            w-full resize-none px-4 pt-4 pb-14
                            bg-transparent text-white placeholder-gray-500
                            focus:outline-none
                            disabled:opacity-50 disabled:cursor-not-allowed
                            overflow-hidden
                        `}
                        style={{ minHeight: '56px' }}
                    />

                    {/* Bottom bar with buttons - fixed at bottom of the container */}
                    <div className="absolute bottom-0 left-0 right-0 flex items-center justify-between px-3 py-2 bg-gray-800">
                        {/* Left side - Tool buttons */}
                        <div className="flex items-center gap-1">
                            {/* Web Search toggle */}
                            <button
                                onClick={() => setSelectedTool(selectedTool === 'websearch' ? 'none' : 'websearch')}
                                className={`
                                    flex items-center gap-1.5 px-3 h-8 rounded-lg text-sm
                                    transition-all duration-200
                                    ${selectedTool === 'websearch'
                                        ? 'bg-blue-600/30 text-blue-400 border border-blue-500/50'
                                        : 'text-gray-400 hover:text-white hover:bg-gray-700 border border-transparent'}
                                `}
                                title="Toggle Web Search"
                            >
                                <GlobeAltIcon className="w-4 h-4" />
                                <span className="hidden sm:inline">Search</span>
                            </button>

                            {/* Knowledge Base toggle */}
                            <button
                                onClick={() => setSelectedTool(selectedTool === 'knowledge' ? 'none' : 'knowledge')}
                                className={`
                                    flex items-center gap-1.5 px-3 h-8 rounded-lg text-sm
                                    transition-all duration-200
                                    ${selectedTool === 'knowledge'
                                        ? 'bg-emerald-600/30 text-emerald-400 border border-emerald-500/50'
                                        : 'text-gray-400 hover:text-white hover:bg-gray-700 border border-transparent'}
                                `}
                                title="Toggle Knowledge Base"
                            >
                                <BookOpenIcon className="w-4 h-4" />
                                <span className="hidden sm:inline">Docs</span>
                            </button>
                        </div>

                        {/* Right side - Send button */}
                        <button
                            onClick={handleSend}
                            disabled={disabled || !input.trim()}
                            className={`
                                w-9 h-9 rounded-lg flex items-center justify-center
                                transition-all duration-200
                                ${disabled || !input.trim()
                                    ? 'bg-gray-700 text-gray-500 cursor-not-allowed'
                                    : 'bg-white text-gray-900 hover:bg-gray-200'}
                            `}
                            title="Send message"
                        >
                            <PaperAirplaneIcon className="w-4 h-4" />
                        </button>
                    </div>
                </div>

                {/* Hint */}
                <p className="text-center text-xs text-gray-600 mt-2">
                    Press Enter to send · Shift+Enter for new line
                    {selectedTool !== 'none' && (
                        <span className="ml-2 text-blue-400">
                            · Using {selectedToolData?.label}
                        </span>
                    )}
                </p>
            </div>
        </div>
    )
}

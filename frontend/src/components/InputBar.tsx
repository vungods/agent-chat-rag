import { useState, useRef, useEffect } from 'react'
import type { KeyboardEvent } from 'react'
import { PaperAirplaneIcon, ChevronDownIcon, GlobeAltIcon, BookOpenIcon } from '@heroicons/react/24/solid'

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
    const [showToolMenu, setShowToolMenu] = useState(false)
    const textareaRef = useRef<HTMLTextAreaElement>(null)
    const menuRef = useRef<HTMLDivElement>(null)

    // Auto-resize textarea
    useEffect(() => {
        const textarea = textareaRef.current
        if (textarea) {
            textarea.style.height = 'auto'
            textarea.style.height = `${Math.min(textarea.scrollHeight, 200)}px`
        }
    }, [input])

    // Close menu on outside click
    useEffect(() => {
        const handleClickOutside = (e: MouseEvent) => {
            if (menuRef.current && !menuRef.current.contains(e.target as Node)) {
                setShowToolMenu(false)
            }
        }
        document.addEventListener('mousedown', handleClickOutside)
        return () => document.removeEventListener('mousedown', handleClickOutside)
    }, [])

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
        if (e.key === 'Enter' && (e.metaKey || e.ctrlKey)) {
            e.preventDefault()
            handleSend()
        }
    }

    const selectedToolData = TOOLS.find(t => t.id === selectedTool)
    const SelectedIcon = selectedToolData?.icon
    const charCount = input.length
    const isNearLimit = charCount > 4000

    return (
        <div className="p-4 md:px-6">
            <div className="flex items-end gap-2 max-w-4xl mx-auto">
                {/* Tool Selector */}
                <div className="relative" ref={menuRef}>
                    <button
                        onClick={() => setShowToolMenu(!showToolMenu)}
                        className={`
                            flex items-center gap-1 px-3 py-3 rounded-xl
                            border transition-all duration-200
                            ${selectedTool !== 'none'
                                ? 'bg-blue-600/20 border-blue-600/50 text-blue-400'
                                : 'bg-gray-800 border-gray-700/50 text-gray-400 hover:text-white'}
                        `}
                    >
                        {SelectedIcon ? (
                            <SelectedIcon className="w-5 h-5" />
                        ) : (
                            <span className="text-sm">Tools</span>
                        )}
                        <ChevronDownIcon className="w-4 h-4" />
                    </button>

                    {/* Dropdown */}
                    {showToolMenu && (
                        <div className="absolute bottom-full left-0 mb-2 w-48 bg-gray-800 rounded-xl border border-gray-700/50 shadow-xl overflow-hidden animate-fadeIn">
                            {TOOLS.map(tool => (
                                <button
                                    key={tool.id}
                                    onClick={() => {
                                        setSelectedTool(tool.id)
                                        setShowToolMenu(false)
                                    }}
                                    className={`
                                        w-full flex items-center gap-3 px-4 py-3 text-left
                                        transition-colors
                                        ${selectedTool === tool.id
                                            ? 'bg-blue-600/20 text-blue-400'
                                            : 'text-gray-300 hover:bg-gray-700/50'}
                                    `}
                                >
                                    {tool.icon && <tool.icon className="w-5 h-5" />}
                                    <span className="text-sm">{tool.label}</span>
                                </button>
                            ))}
                        </div>
                    )}
                </div>

                {/* Input */}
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

                    {charCount > 100 && (
                        <span className={`
                            absolute bottom-2 right-3 text-xs
                            ${isNearLimit ? 'text-orange-400' : 'text-gray-500'}
                        `}>
                            {charCount.toLocaleString()}
                        </span>
                    )}
                </div>

                {/* Send */}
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
                {selectedTool !== 'none' && (
                    <span className="ml-2 text-blue-400">
                        · Using {selectedToolData?.label}
                    </span>
                )}
            </p>
        </div>
    )
}

import { useState } from 'react'
import { useSessions } from '../hooks/useSessions'
import { useApp } from '../contexts/AppContext'
import { PlusIcon, TrashIcon, DocumentDuplicateIcon, ChatBubbleLeftRightIcon, DocumentTextIcon } from '@heroicons/react/24/outline'
import { SparklesIcon } from '@heroicons/react/24/solid'

export function Sidebar() {
    const { currentView, setCurrentView, setCurrentSessionId, setMessages } = useApp()
    const {
        sessions,
        loading,
        currentSessionId,
        fetchSession,
        createSession,
        deleteSession,
        cloneSession,
    } = useSessions()

    const [hoveredId, setHoveredId] = useState<string | null>(null)
    const [isCreating, setIsCreating] = useState(false)

    const handleCreate = async () => {
        setIsCreating(true)
        try {
            setCurrentView('chat')
            await createSession()
        } finally {
            setIsCreating(false)
        }
    }

    const handleSelectSession = (id: string) => {
        setCurrentView('chat')
        fetchSession(id)
    }

    const handleDelete = (e: React.MouseEvent, id: string) => {
        e.stopPropagation()
        if (confirm('Delete this session?')) {
            deleteSession(id)
        }
    }

    const handleClone = (e: React.MouseEvent, id: string) => {
        e.stopPropagation()
        cloneSession(id)
    }

    const handleDocumentsClick = () => {
        setCurrentView('documents')
        setCurrentSessionId(null)
        setMessages([])
    }

    const formatDate = (dateStr: string) => {
        const isoStr = dateStr.endsWith('Z') ? dateStr : dateStr + 'Z'
        const date = new Date(isoStr)
        const now = new Date()
        const diffMs = now.getTime() - date.getTime()
        const diffMins = Math.floor(diffMs / 60000)
        const diffHours = Math.floor(diffMs / 3600000)
        const diffDays = Math.floor(diffMs / 86400000)

        if (diffMins < 1) return 'Just now'
        if (diffMins < 60) return `${diffMins}m ago`
        if (diffHours < 24) return `${diffHours}h ago`
        if (diffDays < 7) return `${diffDays}d ago`

        return date.toLocaleDateString('vi-VN', {
            month: 'short',
            day: 'numeric',
        })
    }

    return (
        <div className="w-72 bg-gray-900 border-r border-gray-800 flex flex-col h-full">
            {/* Header */}
            <div className="p-4 border-b border-gray-800">
                <div className="flex items-center gap-3">
                    <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-emerald-500 to-blue-600 flex items-center justify-center shadow-lg">
                        <SparklesIcon className="w-6 h-6 text-white" />
                    </div>
                    <div>
                        <h1 className="text-lg font-bold text-white">AI Chat</h1>
                        <p className="text-xs text-gray-500">Powered by GPT & Claude</p>
                    </div>
                </div>
            </div>

            {/* Documents Nav */}
            <div className="p-3 border-b border-gray-800">
                <button
                    onClick={handleDocumentsClick}
                    className={`
                        w-full flex items-center gap-3 px-4 py-3 rounded-xl
                        font-medium transition-all duration-200
                        ${currentView === 'documents'
                            ? 'bg-blue-600/20 text-blue-400 border border-blue-600/50'
                            : 'text-gray-400 hover:text-white hover:bg-gray-800'}
                    `}
                >
                    <DocumentTextIcon className="w-5 h-5" />
                    Documents
                </button>
            </div>

            {/* New Chat Button */}
            <div className="p-3">
                <button
                    onClick={handleCreate}
                    disabled={isCreating}
                    className={`
                        w-full flex items-center justify-center gap-2 px-4 py-3 rounded-xl
                        font-medium transition-all duration-200
                        ${isCreating
                            ? 'bg-gray-700 text-gray-400 cursor-wait'
                            : 'bg-gradient-to-r from-blue-600 to-blue-700 hover:from-blue-500 hover:to-blue-600 text-white shadow-lg hover:shadow-blue-500/25'}
                    `}
                >
                    <PlusIcon className={`w-5 h-5 ${isCreating ? 'animate-spin' : ''}`} />
                    {isCreating ? 'Creating...' : 'New Chat'}
                </button>
            </div>

            {/* Sessions List */}
            <div className="flex-1 overflow-y-auto p-2 space-y-1">
                {loading ? (
                    <div className="space-y-2 p-2">
                        {[1, 2, 3].map(i => (
                            <div key={i} className="h-16 bg-gray-800/50 rounded-xl animate-pulse" />
                        ))}
                    </div>
                ) : sessions.length === 0 ? (
                    <div className="text-center py-8 px-4">
                        <ChatBubbleLeftRightIcon className="w-12 h-12 mx-auto mb-3 text-gray-700" />
                        <p className="text-gray-500 text-sm">No conversations yet</p>
                        <p className="text-gray-600 text-xs mt-1">Create a new chat to get started</p>
                    </div>
                ) : (
                    sessions.map(session => {
                        const isActive = currentView === 'chat' && currentSessionId === session.id
                        const isHovered = hoveredId === session.id

                        return (
                            <div
                                key={session.id}
                                onClick={() => handleSelectSession(session.id)}
                                onMouseEnter={() => setHoveredId(session.id)}
                                onMouseLeave={() => setHoveredId(null)}
                                className={`
                                    group flex items-center gap-3 p-3 rounded-xl cursor-pointer
                                    transition-all duration-200
                                    ${isActive
                                        ? 'bg-gray-800 border border-gray-700'
                                        : 'hover:bg-gray-800/50'}
                                `}
                            >
                                <div className={`
                                    w-9 h-9 rounded-lg flex items-center justify-center flex-shrink-0
                                    ${isActive
                                        ? 'bg-gradient-to-br from-blue-500 to-blue-600'
                                        : 'bg-gray-800'}
                                `}>
                                    <ChatBubbleLeftRightIcon className={`w-5 h-5 ${isActive ? 'text-white' : 'text-gray-500'}`} />
                                </div>

                                <div className="flex-1 min-w-0">
                                    <p className={`font-medium truncate ${isActive ? 'text-white' : 'text-gray-300'}`}>
                                        {(session.metadata?.title as string) || 'New Chat'}
                                    </p>
                                    <p className="text-xs text-gray-500 truncate">
                                        {formatDate(session.created_at)}
                                    </p>
                                </div>

                                {/* Actions */}
                                {(isActive || isHovered) && (
                                    <div className="flex gap-1">
                                        <button
                                            onClick={(e) => handleClone(e, session.id)}
                                            className="p-1.5 hover:bg-gray-700 rounded-lg transition-colors"
                                            title="Clone"
                                        >
                                            <DocumentDuplicateIcon className="w-4 h-4 text-gray-400" />
                                        </button>
                                        <button
                                            onClick={(e) => handleDelete(e, session.id)}
                                            className="p-1.5 hover:bg-red-900/50 rounded-lg transition-colors"
                                            title="Delete"
                                        >
                                            <TrashIcon className="w-4 h-4 text-red-400" />
                                        </button>
                                    </div>
                                )}
                            </div>
                        )
                    })
                )}
            </div>

            {/* Footer */}
            <div className="p-3 border-t border-gray-800">
                <p className="text-center text-xs text-gray-600">
                    {sessions.length} conversation{sessions.length !== 1 ? 's' : ''}
                </p>
            </div>
        </div>
    )
}

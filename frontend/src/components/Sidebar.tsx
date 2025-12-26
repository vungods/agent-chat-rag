import { useSessions } from '../hooks/useSessions'
import { PlusIcon, TrashIcon, DocumentDuplicateIcon } from '@heroicons/react/24/outline'

export function Sidebar() {
    const {
        sessions,
        loading,
        currentSessionId,
        fetchSession,
        createSession,
        deleteSession,
        cloneSession,
    } = useSessions()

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

    const formatDate = (dateStr: string) => {
        const date = new Date(dateStr)
        return date.toLocaleDateString('vi-VN', {
            month: 'short',
            day: 'numeric',
            hour: '2-digit',
            minute: '2-digit'
        })
    }

    return (
        <div className="w-64 bg-gray-800 border-r border-gray-700 flex flex-col h-full">
            {/* Header */}
            <div className="p-4 border-b border-gray-700">
                <h1 className="text-xl font-bold text-white flex items-center gap-2">
                    🔥 AI Chat
                </h1>
            </div>

            {/* New Chat Button */}
            <div className="p-3">
                <button
                    onClick={() => createSession()}
                    className="w-full flex items-center justify-center gap-2 px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg transition-colors"
                >
                    <PlusIcon className="w-5 h-5" />
                    New Chat
                </button>
            </div>

            {/* Sessions List */}
            <div className="flex-1 overflow-y-auto p-2">
                {loading ? (
                    <div className="text-gray-400 text-center py-4">Loading...</div>
                ) : sessions.length === 0 ? (
                    <div className="text-gray-400 text-center py-4">No sessions yet</div>
                ) : (
                    <ul className="space-y-1">
                        {sessions.map(session => (
                            <li
                                key={session.id}
                                onClick={() => fetchSession(session.id)}
                                className={`
                  group flex items-center justify-between p-3 rounded-lg cursor-pointer transition-colors
                  ${currentSessionId === session.id
                                        ? 'bg-gray-700 text-white'
                                        : 'hover:bg-gray-700/50 text-gray-300'}
                `}
                            >
                                <div className="flex-1 min-w-0">
                                    <div className="truncate text-sm">
                                        {(session.metadata as { title?: string })?.title || 'Chat'}
                                    </div>
                                    <div className="text-xs text-gray-500">
                                        {formatDate(session.created_at)}
                                    </div>
                                </div>

                                {/* Actions */}
                                <div className="hidden group-hover:flex gap-1">
                                    <button
                                        onClick={(e) => handleClone(e, session.id)}
                                        className="p-1 hover:bg-gray-600 rounded"
                                        title="Clone"
                                    >
                                        <DocumentDuplicateIcon className="w-4 h-4 text-gray-400" />
                                    </button>
                                    <button
                                        onClick={(e) => handleDelete(e, session.id)}
                                        className="p-1 hover:bg-gray-600 rounded"
                                        title="Delete"
                                    >
                                        <TrashIcon className="w-4 h-4 text-red-400" />
                                    </button>
                                </div>
                            </li>
                        ))}
                    </ul>
                )}
            </div>
        </div>
    )
}

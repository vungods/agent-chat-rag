import { useState } from 'react'
import { useAuth } from '../contexts/AuthContext'
import { useFiles, type FileDocument } from '../hooks/useFiles'
import { FileUploadModal } from '../components/common'
import { DocumentIcon, TrashIcon, PlusIcon, MagnifyingGlassIcon, ArrowPathIcon } from '@heroicons/react/24/outline'
import { DocumentTextIcon } from '@heroicons/react/24/solid'

const STATUS_CONFIG = {
    uploading: { color: 'text-blue-400', bg: 'bg-blue-500/20', label: 'Uploading' },
    processing: { color: 'text-yellow-400', bg: 'bg-yellow-500/20', label: 'Processing' },
    indexing: { color: 'text-orange-400', bg: 'bg-orange-500/20', label: 'Indexing' },
    ready: { color: 'text-green-400', bg: 'bg-green-500/20', label: 'Ready' },
    error: { color: 'text-red-400', bg: 'bg-red-500/20', label: 'Error' },
}

function formatFileSize(bytes: number) {
    if (bytes < 1024) return `${bytes} B`
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`
    return `${(bytes / 1024 / 1024).toFixed(1)} MB`
}

function formatDate(dateStr: string) {
    const date = new Date(dateStr)
    return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' })
}

export function DocumentsPage() {
    const { user } = useAuth()
    const { files, loading, error, uploadFiles, deleteFile, refresh } = useFiles()
    const [showUploadModal, setShowUploadModal] = useState(false)
    const [searchQuery, setSearchQuery] = useState('')

    const filteredDocs = files.filter(doc =>
        doc.filename.toLowerCase().includes(searchQuery.toLowerCase())
    )

    const handleUpload = async (filesToUpload: File[]) => {
        await uploadFiles(filesToUpload)
    }

    const handleDelete = async (id: string) => {
        if (confirm('Delete this document?')) {
            await deleteFile(id)
        }
    }

    return (
        <div className="flex-1 flex flex-col h-full bg-gray-900">
            {/* Header */}
            <header className="flex-shrink-0 px-6 py-4 border-b border-gray-800">
                <div className="flex items-center justify-between">
                    <div>
                        <h1 className="text-xl font-bold text-white">Documents</h1>
                        <p className="text-sm text-gray-500">
                            {files.length} documents • {user?.email}
                        </p>
                    </div>
                    <div className="flex items-center gap-2">
                        <button
                            onClick={refresh}
                            className="p-2 hover:bg-gray-700 rounded-lg transition-colors"
                            title="Refresh"
                        >
                            <ArrowPathIcon className="w-5 h-5 text-gray-400" />
                        </button>
                        <button
                            onClick={() => setShowUploadModal(true)}
                            className="flex items-center gap-2 px-4 py-2 bg-gradient-to-r from-blue-600 to-blue-700 hover:from-blue-500 hover:to-blue-600 text-white font-medium rounded-xl transition-all"
                        >
                            <PlusIcon className="w-5 h-5" />
                            Upload
                        </button>
                    </div>
                </div>

                {/* Search */}
                <div className="relative mt-4">
                    <MagnifyingGlassIcon className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-500" />
                    <input
                        type="text"
                        value={searchQuery}
                        onChange={(e) => setSearchQuery(e.target.value)}
                        placeholder="Search documents..."
                        className="w-full pl-10 pr-4 py-2 bg-gray-800 border border-gray-700 rounded-xl text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-blue-500/50"
                    />
                </div>
            </header>

            {/* Content */}
            <div className="flex-1 overflow-y-auto p-6">
                {loading ? (
                    /* Loading State */
                    <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
                        {[1, 2, 3].map(i => (
                            <div key={i} className="h-32 bg-gray-800/50 rounded-xl animate-pulse" />
                        ))}
                    </div>
                ) : error ? (
                    /* Error State */
                    <div className="text-center py-8">
                        <p className="text-red-400">{error}</p>
                        <button onClick={refresh} className="mt-2 text-blue-400 hover:underline">
                            Try again
                        </button>
                    </div>
                ) : filteredDocs.length === 0 ? (
                    /* Empty State */
                    <div className="flex flex-col items-center justify-center h-full text-center">
                        <div className="w-16 h-16 rounded-2xl bg-gray-800 flex items-center justify-center mb-4">
                            <DocumentTextIcon className="w-8 h-8 text-gray-500" />
                        </div>
                        <h2 className="text-lg font-semibold text-white mb-2">No documents yet</h2>
                        <p className="text-gray-500 mb-4">Upload documents to build your knowledge base</p>
                        <button
                            onClick={() => setShowUploadModal(true)}
                            className="px-4 py-2 bg-blue-600 hover:bg-blue-500 text-white rounded-xl transition-colors"
                        >
                            Upload Documents
                        </button>
                    </div>
                ) : (
                    /* Documents Grid */
                    <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
                        {filteredDocs.map(doc => {
                            const statusConfig = STATUS_CONFIG[doc.status]
                            return (
                                <div
                                    key={doc.id}
                                    className="p-4 bg-gray-800/50 rounded-xl border border-gray-700/50 hover:border-gray-600/50 transition-colors group"
                                >
                                    <div className="flex items-start gap-3">
                                        <div className="w-10 h-10 rounded-lg bg-gray-700 flex items-center justify-center flex-shrink-0">
                                            <DocumentIcon className="w-5 h-5 text-gray-400" />
                                        </div>
                                        <div className="flex-1 min-w-0">
                                            <p className="font-medium text-white truncate" title={doc.filename}>
                                                {doc.filename}
                                            </p>
                                            <p className="text-sm text-gray-500">
                                                {formatFileSize(doc.size_bytes)} • {formatDate(doc.created_at)}
                                            </p>
                                        </div>
                                        <button
                                            onClick={() => handleDelete(doc.id)}
                                            className="p-1 hover:bg-gray-700 rounded opacity-0 group-hover:opacity-100 transition-opacity"
                                        >
                                            <TrashIcon className="w-4 h-4 text-red-400" />
                                        </button>
                                    </div>

                                    {/* Status */}
                                    <div className="mt-3 flex items-center justify-between">
                                        <span className={`text-xs px-2 py-1 rounded-full ${statusConfig.bg} ${statusConfig.color}`}>
                                            {statusConfig.label}
                                        </span>
                                        {doc.status === 'ready' && (
                                            <span className="text-xs text-gray-500">
                                                {doc.chunk_count} chunks
                                            </span>
                                        )}
                                        {(doc.status === 'indexing' || doc.status === 'processing') && (
                                            <div className="w-4 h-4 border-2 border-orange-500 border-t-transparent rounded-full animate-spin" />
                                        )}
                                    </div>

                                    {doc.error_message && (
                                        <p className="mt-2 text-xs text-red-400">{doc.error_message}</p>
                                    )}
                                </div>
                            )
                        })}
                    </div>
                )}
            </div>

            {/* Upload Modal */}
            <FileUploadModal
                isOpen={showUploadModal}
                onClose={() => setShowUploadModal(false)}
                onUpload={handleUpload}
                title="Upload Documents"
            />
        </div>
    )
}

import { useState, useCallback } from 'react'
import { Modal } from './Modal'
import { FileDropZone } from './FileDropZone'
import { DocumentIcon, XMarkIcon } from '@heroicons/react/24/outline'

interface FileUploadModalProps {
    isOpen: boolean
    onClose: () => void
    onUpload: (files: File[]) => Promise<void>
    accept?: string
    multiple?: boolean
    maxSize?: number
    title?: string
}

interface UploadingFile {
    file: File
    status: 'pending'
    progress: number
}

export function FileUploadModal({
    isOpen,
    onClose,
    onUpload,
    accept = '.pdf,.txt,.docx,.md',
    multiple = true,
    maxSize = 50 * 1024 * 1024,
    title = 'Upload Documents',
}: FileUploadModalProps) {
    const [files, setFiles] = useState<UploadingFile[]>([])

    const handleFilesSelected = useCallback((selectedFiles: File[]) => {
        const newFiles: UploadingFile[] = selectedFiles.map(file => ({
            file,
            status: 'pending',
            progress: 0,
        }))
        setFiles(prev => [...prev, ...newFiles])
    }, [])

    const removeFile = useCallback((index: number) => {
        setFiles(prev => prev.filter((_, i) => i !== index))
    }, [])

    const handleUpload = useCallback(() => {
        if (files.length === 0) return

        // Close modal immediately - upload continues in background
        const filesToUpload = files.map(f => f.file)
        setFiles([])
        onClose()

        // Fire and forget - upload happens in background
        // useFiles hook will update state as uploads complete
        onUpload(filesToUpload).catch(err => {
            console.error('Upload error:', err)
        })
    }, [files, onUpload, onClose])

    const handleClose = () => {
        setFiles([])
        onClose()
    }

    const formatSize = (bytes: number) => {
        if (bytes < 1024) return `${bytes} B`
        if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`
        return `${(bytes / 1024 / 1024).toFixed(1)} MB`
    }

    return (
        <Modal isOpen={isOpen} onClose={handleClose} title={title} size="lg">
            {/* Drop Zone */}
            <FileDropZone
                onFilesSelected={handleFilesSelected}
                accept={accept}
                multiple={multiple}
                maxSize={maxSize}
            />

            {/* Selected Files */}
            {files.length > 0 && (
                <div className="mt-4 space-y-2 max-h-60 overflow-y-auto">
                    {files.map((f, index) => (
                        <div
                            key={index}
                            className="flex items-center gap-3 p-3 bg-gray-700/50 rounded-lg"
                        >
                            <DocumentIcon className="w-5 h-5 text-gray-400 flex-shrink-0" />

                            <div className="flex-1 min-w-0">
                                <p className="text-sm text-white truncate">{f.file.name}</p>
                                <p className="text-xs text-gray-500">{formatSize(f.file.size)}</p>
                            </div>

                            <button
                                onClick={() => removeFile(index)}
                                className="p-1 hover:bg-gray-600 rounded"
                            >
                                <XMarkIcon className="w-4 h-4 text-gray-400" />
                            </button>
                        </div>
                    ))}
                </div>
            )}

            {/* Actions */}
            <div className="flex justify-end gap-3 mt-6">
                <button
                    onClick={handleClose}
                    className="px-4 py-2 text-gray-400 hover:text-white transition-colors"
                >
                    Cancel
                </button>
                <button
                    onClick={handleUpload}
                    disabled={files.length === 0}
                    className="px-4 py-2 bg-gradient-to-r from-blue-600 to-blue-700 hover:from-blue-500 hover:to-blue-600 text-white font-medium rounded-lg transition-all disabled:opacity-50 disabled:cursor-not-allowed"
                >
                    {`Upload ${files.length > 0 ? `(${files.length})` : ''}`}
                </button>
            </div>
        </Modal>
    )
}

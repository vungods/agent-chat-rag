import { useState, useCallback, type DragEvent } from 'react'
import { DocumentArrowUpIcon } from '@heroicons/react/24/outline'

interface FileDropZoneProps {
    onFilesSelected: (files: File[]) => void
    accept?: string
    multiple?: boolean
    maxSize?: number  // bytes
    disabled?: boolean
}

export function FileDropZone({
    onFilesSelected,
    accept = '.pdf,.txt,.docx,.md',
    multiple = true,
    maxSize = 50 * 1024 * 1024,  // 50MB
    disabled = false,
}: FileDropZoneProps) {
    const [isDragging, setIsDragging] = useState(false)
    const [error, setError] = useState('')

    const validateFiles = useCallback((files: File[]): File[] => {
        const acceptedTypes = accept.split(',').map(t => t.trim().toLowerCase())

        return files.filter(file => {
            // Check extension
            const ext = '.' + file.name.split('.').pop()?.toLowerCase()
            if (!acceptedTypes.includes(ext)) {
                setError(`Invalid file type: ${file.name}`)
                return false
            }
            // Check size
            if (file.size > maxSize) {
                setError(`File too large: ${file.name} (max ${Math.round(maxSize / 1024 / 1024)}MB)`)
                return false
            }
            return true
        })
    }, [accept, maxSize])

    const handleDragOver = useCallback((e: DragEvent) => {
        e.preventDefault()
        if (!disabled) setIsDragging(true)
    }, [disabled])

    const handleDragLeave = useCallback(() => {
        setIsDragging(false)
    }, [])

    const handleDrop = useCallback((e: DragEvent) => {
        e.preventDefault()
        setIsDragging(false)
        setError('')

        if (disabled) return

        const droppedFiles = Array.from(e.dataTransfer.files)
        const validFiles = validateFiles(multiple ? droppedFiles : droppedFiles.slice(0, 1))

        if (validFiles.length > 0) {
            onFilesSelected(validFiles)
        }
    }, [disabled, multiple, validateFiles, onFilesSelected])

    const handleFileInput = useCallback((e: React.ChangeEvent<HTMLInputElement>) => {
        setError('')
        const selectedFiles = Array.from(e.target.files || [])
        const validFiles = validateFiles(selectedFiles)

        if (validFiles.length > 0) {
            onFilesSelected(validFiles)
        }
        e.target.value = ''  // Reset for same file selection
    }, [validateFiles, onFilesSelected])

    return (
        <div
            onDragOver={handleDragOver}
            onDragLeave={handleDragLeave}
            onDrop={handleDrop}
            className={`
                relative border-2 border-dashed rounded-xl p-8 text-center
                transition-all duration-200
                ${isDragging
                    ? 'border-blue-500 bg-blue-500/10'
                    : 'border-gray-600 hover:border-gray-500'}
                ${disabled ? 'opacity-50 cursor-not-allowed' : 'cursor-pointer'}
            `}
        >
            <input
                type="file"
                accept={accept}
                multiple={multiple}
                disabled={disabled}
                onChange={handleFileInput}
                className="absolute inset-0 w-full h-full opacity-0 cursor-pointer disabled:cursor-not-allowed"
            />

            <DocumentArrowUpIcon className={`
                w-12 h-12 mx-auto mb-4
                ${isDragging ? 'text-blue-400' : 'text-gray-500'}
            `} />

            <p className="text-gray-300 font-medium mb-1">
                {isDragging ? 'Drop files here' : 'Drag & drop files here'}
            </p>
            <p className="text-gray-500 text-sm mb-2">
                or click to browse
            </p>
            <p className="text-gray-600 text-xs">
                PDF, TXT, DOCX, MD • Max {Math.round(maxSize / 1024 / 1024)}MB
            </p>

            {error && (
                <p className="text-red-400 text-sm mt-3">{error}</p>
            )}
        </div>
    )
}

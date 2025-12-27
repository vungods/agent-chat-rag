import { useState, useEffect, useCallback } from 'react'
import { useAuth, getAuthHeader } from '../contexts/AuthContext'
import { config } from '../config'

export interface FileDocument {
    id: string
    user_id: string
    filename: string
    content_type: string
    size_bytes: number
    status: 'uploading' | 'processing' | 'indexing' | 'ready' | 'error'
    chunk_count: number
    error_message?: string
    created_at: string
}

export function useFiles() {
    const { token } = useAuth()
    const [files, setFiles] = useState<FileDocument[]>([])
    const [loading, setLoading] = useState(true)
    const [error, setError] = useState<string | null>(null)

    const fetchFiles = useCallback(async () => {
        if (!token) return

        try {
            setLoading(true)
            const res = await fetch(`${config.apiUrl}/files`, {
                headers: getAuthHeader(token),
            })
            if (!res.ok) throw new Error('Failed to fetch files')
            const data = await res.json()
            setFiles(data.files || [])
            setError(null)
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Failed to fetch files')
        } finally {
            setLoading(false)
        }
    }, [token])

    const uploadFile = useCallback(async (file: File): Promise<FileDocument | null> => {
        if (!token) return null

        const formData = new FormData()
        formData.append('file', file)

        try {
            const res = await fetch(`${config.apiUrl}/files`, {
                method: 'POST',
                headers: getAuthHeader(token),
                body: formData,
            })

            if (!res.ok) {
                const err = await res.json()
                throw new Error(err.detail || 'Upload failed')
            }

            const newFile = await res.json()
            setFiles(prev => [newFile, ...prev])
            return newFile
        } catch (err) {
            console.error('Upload error:', err)
            throw err
        }
    }, [token])

    const uploadFiles = useCallback(async (filesToUpload: File[]): Promise<void> => {
        for (const file of filesToUpload) {
            await uploadFile(file)
        }
    }, [uploadFile])

    const deleteFile = useCallback(async (fileId: string): Promise<boolean> => {
        if (!token) return false

        try {
            const res = await fetch(`${config.apiUrl}/files/${fileId}`, {
                method: 'DELETE',
                headers: getAuthHeader(token),
            })

            if (!res.ok) throw new Error('Delete failed')

            setFiles(prev => prev.filter(f => f.id !== fileId))
            return true
        } catch (err) {
            console.error('Delete error:', err)
            return false
        }
    }, [token])

    // Fetch files on mount
    useEffect(() => {
        if (token) {
            fetchFiles()
        }
    }, [token, fetchFiles])

    return {
        files,
        loading,
        error,
        uploadFile,
        uploadFiles,
        deleteFile,
        refresh: fetchFiles,
    }
}

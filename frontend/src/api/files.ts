/**
 * Files API endpoints
 */

import api from './client'
import type { FileDocument, FileListResponse } from '../types'

export const filesApi = {
    /**
     * List all files for current user
     */
    list: (limit = 50, skip = 0) =>
        api.get<FileListResponse>(`/api/files?limit=${limit}&skip=${skip}`),

    /**
     * Get single file metadata
     */
    get: (id: string) => api.get<FileDocument>(`/api/files/${id}`),

    /**
     * Upload a file
     */
    upload: async (file: File): Promise<FileDocument> => {
        const formData = new FormData()
        formData.append('file', file)
        return api.upload<FileDocument>('/api/files', formData)
    },

    /**
     * Delete file (soft delete)
     */
    delete: (id: string) => api.delete<{ status: string; file_id: string }>(`/api/files/${id}`),
}

export default filesApi

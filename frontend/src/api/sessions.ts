/**
 * Session API endpoints
 */

import api from './client'
import type { Session, SessionWithMessages } from '../types'

export const sessionsApi = {
    /**
     * Get all sessions for current user
     */
    list: () => api.get<Session[]>('/api/sessions'),

    /**
     * Get single session with messages
     */
    get: (id: string) => api.get<SessionWithMessages>(`/api/sessions/${id}`),

    /**
     * Create new session
     */
    create: () => api.post<Session>('/api/sessions'),

    /**
     * Delete session (soft delete)
     */
    delete: (id: string) => api.delete<{ status: string }>(`/api/sessions/${id}`),

    /**
     * Clone session with all messages
     */
    clone: (id: string) => api.post<Session>(`/api/sessions/${id}/clone`),
}

export default sessionsApi

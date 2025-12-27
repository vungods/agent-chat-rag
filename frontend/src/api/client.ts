/**
 * Base API client with consistent error handling and auth
 */

import type { ApiError } from '../types'

const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

// Get token from localStorage
function getToken(): string | null {
    return localStorage.getItem('auth_token')
}

// Build headers with auth
function getHeaders(includeAuth = true): HeadersInit {
    const headers: Record<string, string> = {
        'Content-Type': 'application/json',
    }

    if (includeAuth) {
        const token = getToken()
        if (token) {
            headers['Authorization'] = `Bearer ${token}`
        }
    }

    return headers
}

// Custom error class for API errors
export class ApiClientError extends Error {
    status: number
    detail: string

    constructor(message: string, status: number, detail?: string) {
        super(message)
        this.name = 'ApiClientError'
        this.status = status
        this.detail = detail || message
    }
}

// Handle API response
async function handleResponse<T>(response: Response): Promise<T> {
    if (!response.ok) {
        let detail = `Request failed with status ${response.status}`

        try {
            const errorData: ApiError = await response.json()
            detail = errorData.detail || detail
        } catch {
            // Ignore JSON parse error
        }

        throw new ApiClientError(detail, response.status, detail)
    }

    // Handle 204 No Content
    if (response.status === 204) {
        return {} as T
    }

    return response.json()
}

// API client methods
export const api = {
    get: async <T>(path: string, auth = true): Promise<T> => {
        const response = await fetch(`${API_BASE}${path}`, {
            method: 'GET',
            headers: getHeaders(auth),
        })
        return handleResponse<T>(response)
    },

    post: async <T>(path: string, body?: unknown, auth = true): Promise<T> => {
        const response = await fetch(`${API_BASE}${path}`, {
            method: 'POST',
            headers: getHeaders(auth),
            body: body ? JSON.stringify(body) : undefined,
        })
        return handleResponse<T>(response)
    },

    put: async <T>(path: string, body?: unknown, auth = true): Promise<T> => {
        const response = await fetch(`${API_BASE}${path}`, {
            method: 'PUT',
            headers: getHeaders(auth),
            body: body ? JSON.stringify(body) : undefined,
        })
        return handleResponse<T>(response)
    },

    delete: async <T>(path: string, auth = true): Promise<T> => {
        const response = await fetch(`${API_BASE}${path}`, {
            method: 'DELETE',
            headers: getHeaders(auth),
        })
        return handleResponse<T>(response)
    },

    // Special method for file upload
    upload: async <T>(path: string, formData: FormData): Promise<T> => {
        const token = getToken()
        const headers: Record<string, string> = {}

        if (token) {
            headers['Authorization'] = `Bearer ${token}`
        }
        // Don't set Content-Type - browser will set it with boundary

        const response = await fetch(`${API_BASE}${path}`, {
            method: 'POST',
            headers,
            body: formData,
        })
        return handleResponse<T>(response)
    },
}

export default api

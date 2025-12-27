/**
 * Auth API endpoints
 */

import api from './client'
import type { AuthResponse } from '../types'

export const authApi = {
    /**
     * Login with email and password
     */
    login: (email: string, password: string) =>
        api.post<AuthResponse>('/api/auth/login', { email, password }, false),

    /**
     * Register new user
     */
    register: (email: string, password: string, name?: string) =>
        api.post<AuthResponse>('/api/auth/register', { email, password, name: name || '' }, false),
}

export default authApi

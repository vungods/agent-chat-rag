/**
 * Models API endpoints
 */

import api from './client'
import type { ModelsListResponse, PreferenceResponse } from '../types'

export const modelsApi = {
    /**
     * Get all available LLM models grouped by provider
     */
    list: () => api.get<ModelsListResponse>('/api/models', false),

    /**
     * Get current user's model preference
     */
    getPreference: () => api.get<PreferenceResponse>('/api/models/preference'),

    /**
     * Update user's model preference
     */
    setPreference: (provider: string, modelId: string) =>
        api.put<PreferenceResponse>('/api/models/preference', {
            provider,
            model_id: modelId,
        }),
}

export default modelsApi

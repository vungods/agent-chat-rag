// Config helper - reads from window.CONFIG set by environment-specific config file
// Config files: public/config/{app}_{env}.js (chatbot_local.js, chatbot_staging.js, etc.)

declare global {
    interface Window {
        CONFIG: {
            // Environment
            ENV: 'local' | 'staging' | 'production'
            APP: string

            // API Endpoints
            API_URL: string
            WS_URL: string

            // Feature Flags
            ENABLE_FILE_UPLOAD: boolean
            ENABLE_RAG: boolean
            ENABLE_WEB_SEARCH: boolean

            // LLM Defaults
            DEFAULT_PROVIDER: string
            DEFAULT_MODEL: string

            // Debug
            DEBUG: boolean
            LOG_LEVEL: 'debug' | 'info' | 'warn' | 'error'
        }
    }
}

// Type-safe config access with defaults
export const config = {
    // Environment
    get env(): string {
        return window.CONFIG?.ENV || 'local'
    },

    get app(): string {
        return window.CONFIG?.APP || 'chatbot'
    },

    // API Endpoints
    get apiUrl(): string {
        return window.CONFIG?.API_URL || '/api'
    },

    get wsUrl(): string {
        return window.CONFIG?.WS_URL || `ws://${window.location.host}/ws`
    },

    // Feature Flags
    get enableFileUpload(): boolean {
        return window.CONFIG?.ENABLE_FILE_UPLOAD ?? true
    },

    get enableRag(): boolean {
        return window.CONFIG?.ENABLE_RAG ?? true
    },

    get enableWebSearch(): boolean {
        return window.CONFIG?.ENABLE_WEB_SEARCH ?? false
    },

    // LLM Defaults
    get defaultProvider(): string {
        return window.CONFIG?.DEFAULT_PROVIDER || 'openai'
    },

    get defaultModel(): string {
        return window.CONFIG?.DEFAULT_MODEL || 'gpt-4o-mini'
    },

    // Debug
    get debug(): boolean {
        return window.CONFIG?.DEBUG ?? false
    },

    get logLevel(): string {
        return window.CONFIG?.LOG_LEVEL || 'info'
    },

    // Check if production
    get isProduction(): boolean {
        return this.env === 'production'
    },
}

// Log config in debug mode
if (config.debug) {
    console.log(`[Config] ${config.app}_${config.env}`, window.CONFIG)
}

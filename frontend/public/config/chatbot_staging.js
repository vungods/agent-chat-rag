// Chat Application - Staging Environment
// File: public/config/chatbot_staging.js

window.CONFIG = {
    // Environment
    ENV: 'staging',
    APP: 'chatbot',

    // API Endpoints
    API_URL: 'https://api.staging.example.com/api',
    WS_URL: 'wss://api.staging.example.com/api/ws',

    // Feature Flags
    ENABLE_FILE_UPLOAD: true,
    ENABLE_RAG: true,
    ENABLE_WEB_SEARCH: false,

    // LLM Defaults
    DEFAULT_PROVIDER: 'openai',
    DEFAULT_MODEL: 'gpt-4o-mini',

    // Debug
    DEBUG: true,
    LOG_LEVEL: 'info',
}

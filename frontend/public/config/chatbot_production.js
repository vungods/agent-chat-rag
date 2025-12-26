// Chat Application - Production Environment
// File: public/config/chatbot_production.js

window.CONFIG = {
    // Environment
    ENV: 'production',
    APP: 'chatbot',

    // API Endpoints
    API_URL: 'https://api.example.com/api',
    WS_URL: 'wss://api.example.com/api/ws',

    // Feature Flags
    ENABLE_FILE_UPLOAD: true,
    ENABLE_RAG: true,
    ENABLE_WEB_SEARCH: true,

    // LLM Defaults
    DEFAULT_PROVIDER: 'openai',
    DEFAULT_MODEL: 'gpt-4o',

    // Debug
    DEBUG: false,
    LOG_LEVEL: 'warn',
}

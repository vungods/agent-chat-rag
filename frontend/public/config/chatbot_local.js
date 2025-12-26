// Chat Application - Local Environment
// File: public/config/chatbot_local.js

window.CONFIG = {
    // Environment
    ENV: 'local',
    APP: 'chatbot',

    // API Endpoints
    API_URL: 'http://localhost:8000/api',
    WS_URL: 'ws://localhost:8000/api/ws',

    // Feature Flags
    ENABLE_FILE_UPLOAD: true,
    ENABLE_RAG: true,
    ENABLE_WEB_SEARCH: false,

    // LLM Defaults
    DEFAULT_PROVIDER: 'openai',
    DEFAULT_MODEL: 'gpt-4o-mini',

    // Debug
    DEBUG: true,
    LOG_LEVEL: 'debug',
}

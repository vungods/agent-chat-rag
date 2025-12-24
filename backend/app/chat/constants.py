"""Chat module constants and defaults."""

# Default provider
DEFAULT_PROVIDER = "openai"

# OpenAI settings
OPENAI_DEFAULT_MODEL = "gpt-4o-mini"
OPENAI_TEMPERATURE = 0.7
OPENAI_MAX_TOKENS = 4096

# Anthropic settings
ANTHROPIC_DEFAULT_MODEL = "claude-haiku-4-5-20251001"
ANTHROPIC_TEMPERATURE = 0.7
ANTHROPIC_MAX_TOKENS = 4096

# Context settings
MAX_HISTORY_MESSAGES = 20
INCLUDE_SYSTEM_PROMPT = True
DEFAULT_SYSTEM_PROMPT = "You are a helpful AI assistant."

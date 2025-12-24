"""Core module constants and defaults."""

import os

# App info
APP_NAME = "AI Chat Agent"
DEBUG = os.environ.get("DEBUG", "false").lower() == "true"
LOG_LEVEL = os.environ.get("LOG_LEVEL", "INFO")

# MongoDB - read from env with defaults
MONGODB_URI = os.environ.get("MONGODB_URI", "mongodb://localhost:27017")
MONGODB_DB = os.environ.get("MONGODB_DB", "chatdb")

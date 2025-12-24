"""
Tests package initialization.

Auto-loads .env file when tests are imported.
This ensures env vars are available for all tests.

Flow:
    coverage run -m pytest tests/
        ↓
    pytest imports "tests" package
        ↓
    Python runs tests/__init__.py
        ↓
    load_dotenv() called
        ↓
    All env vars available for tests
"""

from dotenv import load_dotenv

# Load .env from project root
load_dotenv()

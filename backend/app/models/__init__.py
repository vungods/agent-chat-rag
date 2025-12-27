"""LLM Models module - manage available models and user preferences."""

from .router import router
from .schemas import LLMModel, UserModelPreference
from .service import (
    add_model,
    delete_model,
    get_active_models,
    get_user_preference,
    set_model_active,
    set_user_preference,
)

__all__ = [
    "router",
    "LLMModel",
    "UserModelPreference",
    "get_active_models",
    "get_user_preference",
    "set_user_preference",
    "add_model",
    "delete_model",
    "set_model_active",
]

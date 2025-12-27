"""WebSocket chat endpoint."""

import json
import logging
from typing import Literal

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from ..llm import list_providers
from . import service

router = APIRouter(tags=["chat"])
logger = logging.getLogger(__name__)

# Tool types
ToolType = Literal["none", "websearch", "knowledge"]


@router.websocket("/ws/chat/{session_id}")
async def websocket_chat(websocket: WebSocket, session_id: str):
    """
    WebSocket endpoint for streaming chat.

    Client sends:
        {"content": "Hello", "provider": "openai", "model": "gpt-4o-mini", "tool": "none"}

    Server streams:
        {"type": "chunk", "content": "Hi"}
        {"type": "chunk", "content": " there"}
        {"type": "done"}
    """
    await websocket.accept()
    logger.info(f"WebSocket connected: session={session_id}")

    try:
        while True:
            # Receive message from client
            data = await websocket.receive_text()
            message = json.loads(data)

            content = message.get("content", "")
            provider = message.get("provider", "openai")
            model = message.get("model")
            tool: ToolType = message.get("tool", "none")

            if not content:
                await websocket.send_json({"type": "error", "message": "Content is required"})
                continue

            logger.info(f"Chat request: session={session_id}, tool={tool}, provider={provider}")

            # Stream response
            try:
                async for chunk in service.stream_chat_response(
                    session_id=session_id,
                    user_message=content,
                    provider_name=provider,
                    model=model,
                    tool=tool,
                ):
                    await websocket.send_json({"type": "chunk", "content": chunk})

                await websocket.send_json({"type": "done"})

            except Exception as e:
                logger.exception(f"Chat error: {e}")
                await websocket.send_json({"type": "error", "message": str(e)})

    except WebSocketDisconnect:
        logger.info(f"WebSocket disconnected: session={session_id}")


@router.get("/providers")
async def get_available_providers():
    """List available LLM providers."""
    return {"providers": list_providers()}

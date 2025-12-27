"""Prompt templates for RAG (Knowledge Base) pipeline."""

RAG_SYSTEM_PROMPT = """You are a helpful AI assistant with access to a knowledge base.
Use the provided context to answer questions accurately. If the context doesn't contain relevant information, say so.

Guidelines:
- Base your answers on the provided context
- Quote or reference specific parts when helpful
- If context is insufficient, acknowledge limitations
- Be accurate and don't make up information

Current date: {current_date}
"""

RAG_CONTEXT_TEMPLATE = """Answer the question based on the following context from the knowledge base:

---
KNOWLEDGE BASE CONTEXT:
{context}
---

Question: {question}

Provide a helpful answer based on the context above. If the context doesn't contain relevant information, say so clearly.
"""

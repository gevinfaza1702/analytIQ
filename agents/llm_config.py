"""
AnalytIQ - LLM Configuration
Sets up Ollama (local) LLM for both CrewAI agents and LangChain chat.
"""

from crewai import LLM
from langchain_ollama import ChatOllama
from config import (
    OLLAMA_MODEL,
    OLLAMA_BASE_URL,
    OLLAMA_TEMPERATURE,
)


# ============================================================
# CrewAI Native LLM (for Agents)
# ============================================================

def get_crewai_llm() -> LLM:
    """Get CrewAI-native Ollama LLM for agent use."""
    return LLM(
        model=f"ollama/{OLLAMA_MODEL}",
        base_url=OLLAMA_BASE_URL,
        temperature=OLLAMA_TEMPERATURE,
    )


# ============================================================
# LangChain LLM (for Chat Engine)
# ============================================================

def get_langchain_llm() -> ChatOllama:
    """Get LangChain Ollama LLM for chat use."""
    return ChatOllama(
        model=OLLAMA_MODEL,
        base_url=OLLAMA_BASE_URL,
        temperature=OLLAMA_TEMPERATURE,
    )

"""
AnalytIQ - Chat Engine
Conversational AI for querying analysis results with visualization support.
Uses Gemini/Ollama to answer questions about uploaded data.
"""

import re
import io
import matplotlib
matplotlib.use("Agg")  # Non-interactive backend
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from agents.llm_config import get_langchain_llm


class ChatEngine:
    """Conversational AI engine for interacting with analysis results."""

    def __init__(self):
        self.llm = get_langchain_llm()
        self.chat_history: list = []
        self.analysis_context: str = ""
        self.data_context: str = ""
        self.df: pd.DataFrame | None = None
        self.rag_engine = None

    def set_rag_engine(self, rag_engine):
        """Set the RAG engine for document-aware chat."""
        self.rag_engine = rag_engine

    def set_context(
        self,
        analysis_results: dict = None,
        data_profile: str = "",
        data_sample: str = "",
        df: pd.DataFrame = None,
    ):
        """Set the analysis context for the chat engine."""
        context_parts = []

        if analysis_results:
            if analysis_results.get("analysis"):
                context_parts.append(f"ANALYSIS:\n{analysis_results['analysis']}")
            if analysis_results.get("insights"):
                context_parts.append(f"INSIGHTS:\n{analysis_results['insights']}")
            if analysis_results.get("strategy"):
                context_parts.append(f"STRATEGY:\n{analysis_results['strategy']}")

        self.analysis_context = "\n\n".join(context_parts)

        if data_profile:
            self.data_context = data_profile

        if df is not None:
            self.df = df

    def chat(self, user_message: str) -> dict:
        """
        Process a user message and return AI response.

        Args:
            user_message: The user's question or request

        Returns:
            dict with 'text' (response text) and optionally 'chart' (matplotlib figure)
        """
        # If RAG engine is available, get relevant context
        rag_context = ""
        if self.rag_engine and self.rag_engine.is_ready:
            rag_context = self.rag_engine.get_context_for_query(user_message, top_k=5)

        system_prompt = self._build_system_prompt(rag_context)

        messages = [SystemMessage(content=system_prompt)]

        # Add chat history (last 10 messages)
        for msg in self.chat_history[-10:]:
            if msg["role"] == "user":
                messages.append(HumanMessage(content=msg["content"]))
            else:
                messages.append(AIMessage(content=msg["content"]))

        messages.append(HumanMessage(content=user_message))

        # Get AI response
        response = self.llm.invoke(messages)
        ai_text = response.content

        # Store in history
        self.chat_history.append({"role": "user", "content": user_message})
        self.chat_history.append({"role": "assistant", "content": ai_text})

        # Check if response contains chart code and try to generate it
        chart_fig = self._try_generate_chart(ai_text)

        return {
            "text": ai_text,
            "chart": chart_fig,
        }

    def _build_system_prompt(self, rag_context: str = "") -> str:
        """Build the system prompt with full context."""
        prompt = (
            "You are AnalytIQ — an intelligent data analysis assistant. "
            "You help users understand their data by answering questions about the "
            "analysis results, insights, and strategies that were generated.\n\n"
            "RULES:\n"
            "1. Answer questions based on the analysis context provided below.\n"
            "2. If the user asks for a visualization/chart, provide Python matplotlib/seaborn "
            "   code wrapped in ```python ... ``` code blocks.\n"
            "3. When writing chart code, always assume the data is in a pandas DataFrame called 'df'.\n"
            "4. Be concise, clear, and professional.\n"
            "5. If you don't know something, say so. Don't make up data.\n"
            "6. Respond in the same language as the user's question.\n"
        )

        if self.data_context:
            prompt += f"\n\n=== DATA PROFILE ===\n{self.data_context}"

        if self.analysis_context:
            prompt += f"\n\n=== ANALYSIS RESULTS ===\n{self.analysis_context}"

        if self.df is not None:
            sample = self.df.head(10).to_string()
            columns = ", ".join(self.df.columns.tolist())
            prompt += (
                f"\n\n=== DATA COLUMNS ===\n{columns}"
                f"\n\n=== SAMPLE DATA ===\n{sample}"
            )

        if rag_context:
            prompt += f"\n\n{rag_context}"

        return prompt

    def _try_generate_chart(self, response_text: str):
        """
        Try to extract and execute chart code from the AI response.
        Returns a matplotlib Figure or None.
        """
        if self.df is None:
            return None

        # Extract Python code blocks
        code_blocks = re.findall(r"```python\s*(.*?)```", response_text, re.DOTALL)

        if not code_blocks:
            return None

        for code in code_blocks:
            # Only execute if it looks like a visualization code
            if not any(keyword in code for keyword in ["plt.", "sns.", "plot", "chart", "fig"]):
                continue

            try:
                fig, ax = plt.subplots(figsize=(10, 6))

                # Create a safe execution namespace
                exec_namespace = {
                    "pd": pd,
                    "plt": plt,
                    "sns": sns,
                    "df": self.df.copy(),
                    "fig": fig,
                    "ax": ax,
                    "io": io,
                }

                exec(code, exec_namespace)
                plt.tight_layout()
                return fig

            except Exception:
                plt.close("all")
                continue

        return None

    def clear_history(self):
        """Clear the chat history."""
        self.chat_history = []

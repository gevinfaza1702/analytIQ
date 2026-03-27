"""
Universal Analytics AI - Web Search Module
Search the web for contextual data using Tavily API or fallback.
"""

import streamlit as st
from ui.styles import gradient_divider, glass_card


def render_websearch_page():
    """Render the web search page."""

    st.markdown("# 🌐 Web Search")
    st.markdown(
        '<p style="color: #8888aa; font-size: 1.1rem;">'
        "Search the web for additional context and data to enrich your analysis."
        "</p>",
        unsafe_allow_html=True,
    )

    st.markdown(gradient_divider(), unsafe_allow_html=True)

    # Search input
    search_query = st.text_input(
        "🔍 Search query...",
        placeholder='e.g. "average customer churn rate in SaaS industry 2024"',
        label_visibility="collapsed",
    )

    col1, col2 = st.columns([3, 1])
    with col1:
        search_type = st.selectbox(
            "🔧 Search Method",
            ["AI Analysis (Ollama)", "Direct Web Search (Tavily API)"],
        )
    with col2:
        max_results = st.number_input("Results", min_value=3, max_value=10, value=5)

    if st.button("🔍 Search", type="primary", use_container_width=True):
        if not search_query.strip():
            st.error("❌ Please enter a search query.")
            return

        if "Tavily" in search_type:
            _tavily_search(search_query, max_results)
        else:
            _ai_search(search_query)

    # Show cached results
    if st.session_state.get("web_search_results"):
        st.markdown(gradient_divider(), unsafe_allow_html=True)
        st.markdown("### 📋 Search Results")

        for i, result in enumerate(st.session_state.web_search_results):
            st.markdown(
                glass_card(
                    f"<div style='padding: 12px;'>"
                    f"<p style='font-size:1rem;font-weight:700;color:#729eff!important;margin:0;'>"
                    f"{i+1}. {result.get('title', 'Untitled')}</p>"
                    f"<p style='color:#c8c8e0!important;font-size:0.9rem;margin:8px 0;'>"
                    f"{result.get('content', '')}</p>"
                    f"<p style='color:#8888aa!important;font-size:0.75rem;margin:0;'>"
                    f"🔗 {result.get('url', '')}</p></div>"
                ),
                unsafe_allow_html=True,
            )

        # Save to analysis context
        if st.button("💾 Add to Analysis Context", use_container_width=True):
            context = "\n\n".join([
                f"[{r.get('title', '')}]: {r.get('content', '')}"
                for r in st.session_state.web_search_results
            ])
            existing = st.session_state.get("web_context", "")
            st.session_state.web_context = existing + "\n\n" + context
            st.success("✅ Web search results added to analysis context!")


def _tavily_search(query: str, max_results: int):
    """Search using Tavily API."""
    import os
    api_key = os.getenv("TAVILY_API_KEY", "")

    if not api_key:
        st.error(
            "❌ Tavily API key not found. Add `TAVILY_API_KEY=your_key` to your `.env` file.\n\n"
            "Get a free key at: https://tavily.com"
        )
        return

    try:
        import requests
        response = requests.post(
            "https://api.tavily.com/search",
            json={
                "api_key": api_key,
                "query": query,
                "max_results": max_results,
                "search_depth": "advanced",
            },
            timeout=15,
        )
        data = response.json()

        if "results" in data:
            st.session_state.web_search_results = [
                {
                    "title": r.get("title", ""),
                    "content": r.get("content", "")[:500],
                    "url": r.get("url", ""),
                }
                for r in data["results"]
            ]
            st.rerun()
        else:
            st.error("❌ No results returned from Tavily.")

    except Exception as e:
        st.error(f"❌ Tavily search failed: {str(e)}")


def _ai_search(query: str):
    """Use AI to generate research-based answers."""
    from langchain_core.messages import HumanMessage, SystemMessage
    from agents.llm_config import get_langchain_llm

    llm = get_langchain_llm()

    with st.spinner("🧠 AI researching..."):
        try:
            messages = [
                SystemMessage(content=(
                    "You are a research assistant. Based on your training data, provide "
                    "comprehensive, factual information about the topic. Structure your "
                    "response with clear sections, statistics, and data points. "
                    "Include industry benchmarks and best practices when relevant. "
                    "Be specific with numbers and percentages."
                )),
                HumanMessage(content=f"Research this topic:\n\n{query}"),
            ]
            response = llm.invoke(messages)

            st.session_state.web_search_results = [{
                "title": f"AI Research: {query}",
                "content": response.content,
                "url": "Generated by AI (Ollama)",
            }]
            st.rerun()

        except Exception as e:
            st.error(f"❌ AI research failed: {str(e)}")

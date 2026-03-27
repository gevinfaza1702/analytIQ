"""
Universal Analytics AI - Chat Page
Interactive chat interface for querying analysis results with visualization support.
"""

import streamlit as st
import matplotlib.pyplot as plt
from chat.chat_engine import ChatEngine
from ui.styles import gradient_divider


def render_chat_page():
    """Render the chat with AI page."""

    st.markdown("# 💬 Chat with Your Data")
    st.markdown(
        '<p style="color: #8888aa; font-size: 1.1rem;">'
        "Ask questions about your analysis results. "
        "I can generate charts and explain insights."
        "</p>",
        unsafe_allow_html=True,
    )

    st.markdown(gradient_divider(), unsafe_allow_html=True)

    # Check prerequisites
    if not st.session_state.get("analysis_results"):
        st.warning(
            "⚠️ Please run the analysis first on the Analysis page."
        )
        return

    # Initialize chat engine
    if "chat_engine" not in st.session_state:
        engine = ChatEngine()

        # Set context from analysis results
        engine.set_context(
            analysis_results=st.session_state.analysis_results,
            data_profile=st.session_state.get("data_profile_text", ""),
            df=st.session_state.get("combined_df"),
        )

        # Set RAG engine if available
        rag_engine = st.session_state.get("rag_engine")
        if rag_engine:
            engine.set_rag_engine(rag_engine)

        st.session_state.chat_engine = engine

    if "chat_messages" not in st.session_state:
        st.session_state.chat_messages = [
            {
                "role": "assistant",
                "content": (
                    "👋 Hi! I've reviewed your data analysis results. "
                    "Ask me anything about:\n\n"
                    "- 📊 **Data patterns & statistics**\n"
                    "- 💡 **Business insights**\n"
                    "- 🎯 **Strategy recommendations**\n"
                    "- 📈 **Generate charts** (just ask me to create a visualization!)\n\n"
                    "What would you like to know?"
                ),
            }
        ]

    # ---- Chat History Display ----
    for msg in st.session_state.chat_messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

            # Show chart if attached
            if msg.get("chart") is not None:
                st.pyplot(msg["chart"])

    # ---- Chat Input ----
    if prompt := st.chat_input("Ask about your data..."):
        # Add user message
        st.session_state.chat_messages.append({"role": "user", "content": prompt})

        with st.chat_message("user"):
            st.markdown(prompt)

        # Get AI response
        with st.chat_message("assistant"):
            with st.spinner("🧠 Thinking..."):
                try:
                    response = st.session_state.chat_engine.chat(prompt)
                    ai_text = response["text"]
                    chart_fig = response.get("chart")

                    st.markdown(ai_text)

                    msg_data = {"role": "assistant", "content": ai_text}

                    if chart_fig is not None:
                        st.pyplot(chart_fig)
                        msg_data["chart"] = chart_fig

                    st.session_state.chat_messages.append(msg_data)

                except Exception as e:
                    error_msg = f"❌ Error: {str(e)}"
                    st.error(error_msg)
                    st.session_state.chat_messages.append(
                        {"role": "assistant", "content": error_msg}
                    )

    # ---- Sidebar Quick Actions ----
    with st.sidebar:
        st.markdown("---")
        st.markdown("### 💡 Quick Questions")

        quick_questions = [
            "Summarize the key findings",
            "What are the top 3 insights?",
            "Show me a chart of the most important trend",
            "What strategy should I prioritize first?",
            "Are there any data quality issues?",
        ]

        for q in quick_questions:
            if st.button(f"📌 {q}", key=f"quick_{q}", use_container_width=True):
                st.session_state.chat_messages.append({"role": "user", "content": q})
                st.rerun()

        st.markdown("---")
        if st.button("🗑️ Clear Chat History", use_container_width=True):
            st.session_state.chat_messages = [st.session_state.chat_messages[0]]
            st.session_state.chat_engine.clear_history()
            st.rerun()

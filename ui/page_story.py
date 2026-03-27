"""
Universal Analytics AI - Data Storytelling Page
AI generates a narrative story from the data analysis results.
"""

import streamlit as st
from langchain_core.messages import HumanMessage, SystemMessage
from agents.llm_config import get_langchain_llm
from ui.styles import gradient_divider, glass_card


def render_story_page():
    """Render the data storytelling page."""

    st.markdown("# 📖 Data Storytelling")
    st.markdown(
        '<p style="color: #8888aa; font-size: 1.1rem;">'
        "AI transforms your analysis into a compelling data narrative."
        "</p>",
        unsafe_allow_html=True,
    )

    st.markdown(gradient_divider(), unsafe_allow_html=True)

    results = st.session_state.get("analysis_results")
    if not results:
        st.warning("⚠️ Please run the analysis first on the Analysis page.")
        return

    # Story style selector
    col1, col2 = st.columns(2)
    with col1:
        style = st.selectbox("📝 Story Style", [
            "Executive Summary",
            "Technical Deep Dive",
            "Business Presentation",
            "Casual Blog Post",
        ])
    with col2:
        language = st.selectbox("🌐 Language", ["English", "Bahasa Indonesia"])

    if st.button("✍️ Generate Story", type="primary", use_container_width=True):
        _generate_story(results, style, language)

    # Show cached story
    if st.session_state.get("data_story"):
        st.markdown(gradient_divider(), unsafe_allow_html=True)
        st.markdown("### 📖 Your Data Story")
        st.markdown(
            glass_card(
                f"<div style='padding: 20px; line-height: 1.8; color: #c8c8e0 !important;'>"
                f"{st.session_state.data_story.replace(chr(10), '<br>')}"
                f"</div>"
            ),
            unsafe_allow_html=True,
        )

        # Download story
        st.download_button(
            "📥 Download Story as Text",
            data=st.session_state.data_story,
            file_name="data_story.txt",
            mime="text/plain",
            use_container_width=True,
        )


def _generate_story(results: dict, style: str, language: str):
    """Generate a data story using AI."""

    style_prompts = {
        "Executive Summary": "Write a concise executive summary with key findings, impact metrics, and recommendations. Use bullet points for key takeaways.",
        "Technical Deep Dive": "Write a detailed technical analysis covering methodology, statistical findings, data patterns, and technical recommendations.",
        "Business Presentation": "Write a presentation-style narrative with clear headers, compelling statistics, and actionable business recommendations.",
        "Casual Blog Post": "Write an engaging, easy-to-read blog post that makes the data findings accessible to a general audience. Use analogies and simple language.",
    }

    lang_instruction = "Write in Bahasa Indonesia." if language == "Bahasa Indonesia" else "Write in English."

    # Build context
    context_parts = []
    for key in ["analysis", "insights", "strategy", "report"]:
        if results.get(key):
            context_parts.append(f"[{key.upper()}]\n{results[key]}")

    profile_text = st.session_state.get("data_profile_text", "")
    if profile_text:
        context_parts.append(f"[DATA PROFILE]\n{profile_text}")

    context = "\n\n".join(context_parts)

    system_prompt = (
        f"You are a professional data storyteller. {style_prompts[style]} "
        f"{lang_instruction} "
        "Transform the analysis data below into a compelling narrative. "
        "Include specific numbers, percentages, and metrics from the data. "
        "Make it engaging and insightful. Use markdown formatting."
    )

    llm = get_langchain_llm()

    with st.spinner("✍️ Crafting your data story..."):
        try:
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=f"Create a data story from this analysis:\n\n{context}"),
            ]
            response = llm.invoke(messages)
            st.session_state.data_story = response.content
            st.rerun()
        except Exception as e:
            st.error(f"❌ Story generation failed: {str(e)}")

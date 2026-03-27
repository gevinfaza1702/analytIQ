"""
Universal Analytics AI - Custom Agent Builder Page
Let users create and run custom AI agents with configurable role, goal, and backstory.
"""

import streamlit as st
from ui.styles import gradient_divider, glass_card


def render_agent_builder_page():
    """Render the custom agent builder page."""

    st.markdown("# 🤖 Custom Agent Builder")
    st.markdown(
        '<p style="color: #8888aa; font-size: 1.1rem;">'
        "Design your own AI agent — set the role, goal, and backstory."
        "</p>",
        unsafe_allow_html=True,
    )

    st.markdown(gradient_divider(), unsafe_allow_html=True)

    # Agent templates
    st.markdown("### 📋 Quick Templates")
    template_cols = st.columns(4)
    templates = [
        ("🏦 Financial Analyst", "Senior Financial Analyst",
         "Analyze financial data for profitability, risk, and investment opportunities.",
         "Expert financial analyst with CFA certification and 10+ years in investment banking."),
        ("🏥 Healthcare Analyst", "Healthcare Data Specialist",
         "Analyze medical/health data for patient outcomes, operational efficiency, and cost optimization.",
         "Healthcare analytics expert with experience in hospital operations and clinical data analysis."),
        ("📦 Supply Chain Advisor", "Supply Chain Optimization Expert",
         "Optimize logistics, inventory management, and supply chain efficiency from data.",
         "Supply chain specialist who has optimized operations for Fortune 500 manufacturing companies."),
        ("📱 Marketing Analyst", "Digital Marketing Strategist",
         "Analyze marketing data for campaign performance, ROI, and growth opportunities.",
         "Digital marketing expert with expertise in SEO, paid ads, social media analytics, and growth hacking."),
    ]

    for i, (label, role, goal, backstory) in enumerate(templates):
        with template_cols[i]:
            if st.button(label, key=f"template_{i}", use_container_width=True):
                st.session_state.custom_role = role
                st.session_state.custom_goal = goal
                st.session_state.custom_backstory = backstory

    st.markdown(gradient_divider(), unsafe_allow_html=True)

    # Agent configuration
    st.markdown("### ⚙️ Configure Your Agent")

    role = st.text_input(
        "🎭 Agent Role",
        value=st.session_state.get("custom_role", "Senior Data Analyst"),
        placeholder="e.g. Financial Risk Analyst",
    )

    goal = st.text_area(
        "🎯 Agent Goal",
        value=st.session_state.get("custom_goal",
            "Analyze the provided data and generate actionable insights."),
        height=80,
        placeholder="What should this agent accomplish?",
    )

    backstory = st.text_area(
        "📖 Agent Backstory",
        value=st.session_state.get("custom_backstory",
            "You are an expert analyst with deep domain expertise."),
        height=80,
        placeholder="What is this agent's background and expertise?",
    )

    custom_prompt = st.text_area(
        "💬 Custom Instructions (optional)",
        height=80,
        placeholder="Any additional instructions for the agent...",
    )

    st.markdown(gradient_divider(), unsafe_allow_html=True)

    # Data context
    has_data = st.session_state.get("combined_df") is not None
    has_analysis = st.session_state.get("analysis_results") is not None

    st.markdown("### 📊 Data Context")
    context_options = []
    if has_data:
        context_options.append("📊 Uploaded Data Profile")
    if has_analysis:
        context_options.append("📋 Previous Analysis Results")
    context_options.append("📝 Custom Text Input")

    selected_contexts = st.multiselect("Include context:", context_options, default=context_options[:1])

    custom_text = ""
    if "📝 Custom Text Input" in selected_contexts:
        custom_text = st.text_area("Enter custom data/text:", height=100)

    # Run button
    if st.button("🚀 Run Custom Agent", type="primary", use_container_width=True):
        _run_custom_agent(role, goal, backstory, custom_prompt, selected_contexts, custom_text)

    # Display results
    if st.session_state.get("custom_agent_result"):
        st.markdown(gradient_divider(), unsafe_allow_html=True)
        st.markdown("### 📋 Agent Output")
        st.markdown(
            glass_card(
                f"<div style='padding: 16px; line-height: 1.8; color: #c8c8e0 !important;'>"
                f"{st.session_state.custom_agent_result.replace(chr(10), '<br>')}"
                f"</div>"
            ),
            unsafe_allow_html=True,
        )
        st.download_button(
            "📥 Download Output",
            data=st.session_state.custom_agent_result,
            file_name="custom_agent_output.txt",
            mime="text/plain",
            use_container_width=True,
        )


def _run_custom_agent(role, goal, backstory, custom_prompt, contexts, custom_text):
    """Run the custom agent with provided configuration."""
    from langchain_core.messages import HumanMessage, SystemMessage
    from agents.llm_config import get_langchain_llm

    # Build context
    context_parts = []

    if "📊 Uploaded Data Profile" in contexts:
        profile = st.session_state.get("data_profile_text", "")
        if profile:
            context_parts.append(f"[DATA PROFILE]\n{profile}")

        df = st.session_state.get("combined_df")
        if df is not None:
            context_parts.append(f"[SAMPLE DATA]\n{df.head(20).to_string()}")

    if "📋 Previous Analysis Results" in contexts:
        results = st.session_state.get("analysis_results", {})
        for key in ["analysis", "insights", "strategy"]:
            if results.get(key):
                context_parts.append(f"[{key.upper()}]\n{results[key][:2000]}")

    if custom_text:
        context_parts.append(f"[CUSTOM INPUT]\n{custom_text}")

    context = "\n\n".join(context_parts)

    system_prompt = (
        f"You are a {role}.\n\n"
        f"GOAL: {goal}\n\n"
        f"BACKSTORY: {backstory}\n\n"
    )
    if custom_prompt:
        system_prompt += f"ADDITIONAL INSTRUCTIONS: {custom_prompt}\n\n"

    system_prompt += (
        "Provide a comprehensive, professional analysis based on the data context provided. "
        "Be specific with numbers, percentages, and actionable recommendations."
    )

    llm = get_langchain_llm()

    with st.spinner(f"🤖 {role} is working..."):
        try:
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=f"Analyze the following:\n\n{context}" if context else "Provide your analysis."),
            ]
            response = llm.invoke(messages)
            st.session_state.custom_agent_result = response.content
            st.rerun()
        except Exception as e:
            st.error(f"❌ Agent failed: {str(e)}")

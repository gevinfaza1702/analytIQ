"""
📊 AnalytIQ
Main Streamlit Application Entry Point
Autonomous data analysis platform powered by multi-agent AI.
"""

import streamlit as st
from ui.styles import inject_custom_css, gradient_divider
from ui.page_upload import render_upload_page
from ui.page_analysis import render_analysis_page
from ui.page_chat import render_chat_page
from ui.page_reports import render_reports_page
from ui.page_history import render_history_page
from ui.page_sql import render_sql_page
from ui.page_dashboard import render_dashboard_page
from ui.page_predict import render_predict_page
from ui.page_story import render_story_page
from ui.page_database import render_database_page
from ui.page_sentiment import render_sentiment_page
from ui.page_timeseries import render_timeseries_page
from ui.page_abtest import render_abtest_page
from ui.page_catalog import render_catalog_page
from ui.page_websearch import render_websearch_page
from ui.page_agent_builder import render_agent_builder_page
from ui.page_chart_builder import render_chart_builder_page
from ui.page_scheduled import render_scheduled_page
from ui.page_settings import render_settings_page
from config import APP_NAME, APP_ICON, APP_VERSION


# ============================================================
# Page Configuration
# ============================================================
st.set_page_config(
    page_title=APP_NAME,
    page_icon=APP_ICON,
    layout="wide",
    initial_sidebar_state="expanded",
)

# Inject custom CSS
st.markdown(inject_custom_css(), unsafe_allow_html=True)


# ============================================================
# Helper
# ============================================================
def _get_page_index() -> int:
    """Get the current page index based on session state."""
    current = st.session_state.get("current_page", "upload")
    mapping = {
        "upload": 0, "analysis": 1, "dashboard": 2, "predict": 3,
        "timeseries": 4, "abtest": 5, "sentiment": 6, "story": 7,
        "chat": 8, "sql": 9, "database": 10, "websearch": 11,
        "agent_builder": 12, "chart_builder": 13,
        "reports": 14, "scheduled": 15, "catalog": 16,
        "history": 17, "settings": 18,
    }
    return mapping.get(current, 0)


# ============================================================
# Sidebar Navigation
# ============================================================
with st.sidebar:
    import base64, pathlib
    _logo_path = pathlib.Path(__file__).parent / "assets" / "img" / "logo.png"
    if _logo_path.exists():
        _logo_b64 = base64.b64encode(_logo_path.read_bytes()).decode()
        st.markdown(
            f"""
            <div style="text-align: center; padding: 0px 0;">
                <img src="data:image/png;base64,{_logo_b64}"
                     style="max-width: 200px; margin-bottom: 8px;" />
                <p style="color: #666688; font-size: 0.8rem; margin: 0;">v{APP_VERSION}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f"""
            <div style="text-align: center; padding: 20px 0;">
                <h2 style="
                    color: #fafafa;
                    font-size: 1.3rem;
                    margin: 8px 0 4px 0;
                    letter-spacing: -0.025em;
                ">{APP_NAME}</h2>
                <p style="color: #a1a1aa; font-size: 0.8rem; margin: 0;">v{APP_VERSION}</p>
            </div>
            """,
            unsafe_allow_html=True,
    )

    st.markdown(gradient_divider(), unsafe_allow_html=True)

    # Navigation
    page = st.radio(
        "Navigation",
        options=[
            "📤 Upload", "🔬 Analysis", "📊 Dashboard", "🔮 Predict",
            "📈 Time Series", "🧪 A/B Test", "💬 Sentiment", "📖 Story",
            "💬 Chat", "🗃️ SQL", "🗄️ Database", "🌐 Web Search",
            "🤖 Agent Builder", "📊 Chart Builder",
            "📥 Reports", "🔄 Scheduled", "🗂️ Catalog",
            "📜 History", "⚙️ Settings",
        ],
        index=_get_page_index(),
        label_visibility="collapsed",
    )

    st.markdown(gradient_divider(), unsafe_allow_html=True)

    # Status indicators
    st.markdown("### 📊 Status")

    has_data = bool(st.session_state.get("parsed_files"))
    has_analysis = bool(st.session_state.get("analysis_results"))

    st.markdown(
        f"""
        <div style="font-size: 0.9rem; line-height: 2;">
            {"✅" if has_data else "⬜"} Data Uploaded<br>
            {"✅" if has_analysis else "⬜"} Analysis Complete<br>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # LLM indicator
    st.markdown(
        f"""
        <div style="
            margin-top: 12px;
            padding: 8px 12px;
            background: rgba(114, 158, 255, 0.1);
            border-radius: 8px;
            font-size: 0.85rem;
        ">
            🧠 LLM: <strong style="color: #729eff !important;">OLLAMA</strong><br>
            🤖 Agents: <strong style="color: #a78bfa !important;">9 AI Agents</strong>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Footer
    st.markdown(
        """
        <div style="
            margin-top: 40px;
            text-align: center; font-size: 0.75rem; color: #444466;
        ">
            Powered by CrewAI + Gemini + Ollama
        </div>
        """,
        unsafe_allow_html=True,
    )


# ============================================================
# Page Router
# ============================================================
if "📤 Upload" in page:
    render_upload_page()
elif "🔬 Analysis" in page:
    render_analysis_page()
elif "Dashboard" in page and "Chart" not in page:
    render_dashboard_page()
elif "🔮 Predict" in page:
    render_predict_page()
elif "📈 Time Series" in page:
    render_timeseries_page()
elif "🧪 A/B Test" in page:
    render_abtest_page()
elif "Sentiment" in page:
    render_sentiment_page()
elif "📖 Story" in page:
    render_story_page()
elif "Chat" in page:
    render_chat_page()
elif "🗃️ SQL" in page:
    render_sql_page()
elif "🗄️ Database" in page:
    render_database_page()
elif "🌐 Web Search" in page:
    render_websearch_page()
elif "Agent Builder" in page:
    render_agent_builder_page()
elif "Chart Builder" in page:
    render_chart_builder_page()
elif "📥 Reports" in page:
    render_reports_page()
elif "🔄 Scheduled" in page:
    render_scheduled_page()
elif "🗂️ Catalog" in page:
    render_catalog_page()
elif "📜 History" in page:
    render_history_page()
elif "⚙️ Settings" in page:
    render_settings_page()

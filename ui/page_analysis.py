"""
Universal Analytics AI - Analysis Dashboard Page
Displays agent pipeline progress with animated steps and auto-renders charts.
"""

import re
import streamlit as st
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
from ui.styles import glass_card, gradient_divider, status_badge
from agents.crew_pipeline import run_analysis_pipeline
from modules.analysis_history import AnalysisHistory


def render_analysis_page():
    """Render the analysis dashboard page."""

    st.markdown("# 🔬 Analysis Dashboard")
    st.markdown(
        '<p style="color: #8888aa; font-size: 1.1rem;">'
        "Watch our AI agents work together to analyze your data."
        "</p>",
        unsafe_allow_html=True,
    )

    st.markdown(gradient_divider(), unsafe_allow_html=True)

    # ---- Display Results (from history or pipeline) ----
    if st.session_state.get("analysis_results"):
        _display_results()
        return

    # Check prerequisites for new analysis
    if not st.session_state.get("parsed_files"):
        st.warning("⚠️ Please upload data first on the Upload page.")
        return

    # ---- Run Analysis Pipeline ----
    if st.session_state.get("run_analysis"):
        _run_pipeline()


# ============================================================
# Animated Pipeline Runner
# ============================================================

AGENT_STEPS = [
    ("🔎", "Data Quality Auditor", "Auditing data completeness & quality"),
    ("🔍", "Data Analyst", "Analyzing raw data patterns & statistics"),
    ("🚨", "Anomaly Hunter", "Detecting outliers & unusual patterns"),
    ("💡", "Insight Generator", "Transforming findings into business insights"),
    ("🔮", "Predictive Analyst", "Identifying forecasting opportunities"),
    ("🎯", "Strategy Architect", "Building actionable recommendations"),
    ("🏆", "Competitive Researcher", "Benchmarking against industry standards"),
    ("📊", "Visualization Advisor", "Recommending data visualizations"),
    ("📝", "Report Writer", "Compiling executive report"),
]


def _render_agent_card(icon, name, desc, state="pending"):
    """Generate HTML for a single agent step card."""
    css_class = {
        "pending": "",
        "running": "active",
        "done": "completed",
        "error": "error-step",
    }.get(state, "")

    badge_map = {
        "pending": ("⬜ Pending", "running"),
        "running": ("⏳ Running...", "running"),
        "done": ("✅ Done", "done"),
        "error": ("❌ Error", "error"),
    }
    badge_text, badge_status = badge_map.get(state, ("⬜ Pending", "running"))

    return f"""<div class="agent-step {css_class}">
        <span style="font-size: 1.5rem;">{icon}</span>
        <div>
            <strong style="color: #c8c8e0 !important;">{name}</strong>
            <br><span style="color: #8888aa; font-size: 0.85rem;">{desc}</span>
        </div>
        <span style="margin-left: auto;">{status_badge(badge_text, badge_status)}</span>
    </div>"""


def _run_pipeline():
    """Execute the multi-agent pipeline with animated step-by-step progress."""
    results = st.session_state.get("analysis_results")
    if results:
        return

    # Prepare context
    data_profile_text = st.session_state.get("data_profile_text", "")
    data_sample = ""
    if st.session_state.get("combined_df") is not None:
        data_sample = st.session_state.combined_df.head(30).to_string()

    document_text = "\n\n".join(st.session_state.get("document_texts", []))
    output_language = st.session_state.get("output_language", "english")

    # Optional comparison context
    comparison_text = st.session_state.get("comparison_text", "")

    st.markdown("### 🤖 Agent Pipeline")
    progress_bar = st.progress(0, text="⏳ Initializing agents...")

    # Create agent step containers
    containers = [st.empty() for _ in AGENT_STEPS]

    # Show all as pending
    for i, (icon, name, desc) in enumerate(AGENT_STEPS):
        containers[i].markdown(_render_agent_card(icon, name, desc, "pending"), unsafe_allow_html=True)

    # Run the analysis
    try:
        # Animate: show first agent as running
        containers[0].markdown(
            _render_agent_card(*AGENT_STEPS[0][:3], "running"),
            unsafe_allow_html=True,
        )
        progress_bar.progress(10, text=f"⏳ {AGENT_STEPS[0][1]} is working...")

        # Build full context with comparison if available
        full_doc = document_text
        if comparison_text:
            full_doc = comparison_text + "\n\n" + document_text

        results = run_analysis_pipeline(
            data_profile=data_profile_text,
            data_sample=data_sample,
            document_text=full_doc,
            language=output_language,
        )

        # Animate all steps to done
        for i, (icon, name, desc) in enumerate(AGENT_STEPS):
            containers[i].markdown(_render_agent_card(icon, name, desc, "done"), unsafe_allow_html=True)

        progress_bar.progress(100, text="✅ Analysis complete!")

        # Save results
        st.session_state.analysis_results = results
        st.session_state.run_analysis = False

        # Auto-save to history
        _save_to_history(results, output_language)

        st.rerun()

    except Exception as e:
        # Show error on all still-pending agents
        for i, (icon, name, desc) in enumerate(AGENT_STEPS):
            containers[i].markdown(_render_agent_card(icon, name, desc, "error"), unsafe_allow_html=True)

        progress_bar.progress(0, text="❌ Error occurred")
        st.error(f"Analysis failed: {str(e)}")
        st.session_state.run_analysis = False


def _save_to_history(results: dict, language: str):
    """Auto-save analysis results to history database."""
    try:
        filenames = [pf["filename"] for pf in st.session_state.get("parsed_files", [])]
        filename = ", ".join(filenames) if filenames else "Unknown"

        row_count = 0
        col_count = 0
        df = st.session_state.get("combined_df")
        if df is not None:
            row_count = len(df)
            col_count = len(df.columns)

        history = AnalysisHistory()
        history.save_analysis(
            filename=filename,
            results=results,
            language=language,
            data_profile=st.session_state.get("data_profile_text", ""),
            row_count=row_count,
            col_count=col_count,
        )
    except Exception:
        pass  # Don't fail analysis over history save error


# ============================================================
# Results Display with Auto Chart Rendering
# ============================================================

def _display_results():
    """Display analysis results in organized tabs."""
    results = st.session_state.analysis_results

    st.markdown("### ✅ Analysis Complete")
    st.markdown(gradient_divider(), unsafe_allow_html=True)

    # Results in tabs
    tabs = st.tabs([
        "📋 Report",
        "🔎 Quality",
        "🔍 Analysis",
        "🚨 Anomalies",
        "💡 Insights",
        "🔮 Predictions",
        "🎯 Strategy",
        "🏆 Competitive",
        "📊 Visualizations",
    ])

    with tabs[0]:
        if results.get("report"):
            st.markdown(
                glass_card(f"<div style='line-height: 1.8;'>{_md_to_html(results['report'])}</div>"),
                unsafe_allow_html=True,
            )
        else:
            st.info("No executive report generated.")

    with tabs[1]:
        if results.get("data_quality"):
            st.markdown(results["data_quality"])
        else:
            st.info("No data quality audit results.")

    with tabs[2]:
        if results.get("analysis"):
            st.markdown(results["analysis"])
        else:
            st.info("No analysis results.")

    with tabs[3]:
        if results.get("anomalies"):
            st.markdown(results["anomalies"])
        else:
            st.info("No anomaly detection results.")

    with tabs[4]:
        if results.get("insights"):
            st.markdown(results["insights"])
        else:
            st.info("No insights generated.")

    with tabs[5]:
        if results.get("predictions"):
            st.markdown(results["predictions"])
        else:
            st.info("No predictions generated.")

    with tabs[6]:
        if results.get("strategy"):
            st.markdown(results["strategy"])
        else:
            st.info("No strategy generated.")

    with tabs[7]:
        if results.get("competitive"):
            st.markdown(results["competitive"])
        else:
            st.info("No competitive analysis generated.")

    with tabs[8]:
        if results.get("visualizations"):
            st.markdown(results["visualizations"])
            st.markdown(gradient_divider(), unsafe_allow_html=True)
            _render_visualizations(results["visualizations"])
        else:
            st.info("No visualizations recommended.")

    # Re-analysis button
    st.markdown(gradient_divider(), unsafe_allow_html=True)
    col1, col2 = st.columns([3, 1])
    with col1:
        st.markdown(
            '<p style="color: #8888aa;">'
            '💬 Head to <strong>Chat</strong> to ask questions, '
            'or <strong>Reports</strong> to download PDF/PPT.'
            "</p>",
            unsafe_allow_html=True,
        )
    with col2:
        if st.button("🔄 Re-analyze", use_container_width=True):
            st.session_state.analysis_results = None
            st.session_state.run_analysis = True
            st.rerun()


# ============================================================
# Auto Chart Renderer
# ============================================================

def _render_visualizations(viz_text: str):
    """Extract Python code blocks and auto-render charts."""
    code_blocks = re.findall(r"```(?:python)?\s*(.*?)```", viz_text, re.DOTALL)

    if not code_blocks:
        return

    df = st.session_state.get("combined_df")
    if df is None:
        return

    st.markdown("#### 📈 Auto-Generated Charts")

    rendered = 0
    for i, code in enumerate(code_blocks):
        # Only execute if it looks like chart code
        chart_keywords = ["plt.", "sns.", "plot(", "bar(", "hist(", "scatter(", "pie(", "figure(", "subplot"]
        if not any(kw in code for kw in chart_keywords):
            continue

        # Clean up common issues in generated code
        code = _sanitize_chart_code(code)

        try:
            fig, ax = plt.subplots(figsize=(10, 6))

            exec_namespace = {
                "pd": pd,
                "np": __import__("numpy"),
                "plt": plt,
                "sns": sns,
                "df": df.copy(),
                "fig": fig,
                "ax": ax,
            }

            exec(code, exec_namespace)

            # Check if the exec created a new figure
            if "fig" in exec_namespace and exec_namespace["fig"] != fig:
                fig = exec_namespace["fig"]

            plt.tight_layout()
            st.pyplot(fig)
            plt.close(fig)
            rendered += 1

        except Exception as e:
            with st.expander(f"⚠️ Chart {i + 1} failed — click to see error"):
                st.code(str(e))
                st.code(code, language="python")
            plt.close("all")

    if rendered == 0:
        st.caption("⚠️ No charts could be auto-rendered. Check the code blocks above.")


def _sanitize_chart_code(code: str) -> str:
    """Clean common issues in AI-generated chart code."""
    # Remove plt.show() — Streamlit doesn't need it
    code = code.replace("plt.show()", "")

    # Remove any file save operations
    code = re.sub(r"plt\.savefig\(.*?\)", "", code)
    code = re.sub(r"fig\.savefig\(.*?\)", "", code)

    # Remove standalone figure/axes creation if we already provide them
    # (but keep if they use subplots with multiple axes)
    if "subplots(" not in code and "subplot(" not in code:
        code = re.sub(r"fig\s*=\s*plt\.figure\(.*?\)\n?", "", code)

    return code.strip()


def _md_to_html(text: str) -> str:
    """Simple markdown to HTML conversion for display in glass cards."""
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"\*(.+?)\*", r"<em>\1</em>", text)
    text = text.replace("\n", "<br>")
    return text

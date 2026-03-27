"""
Universal Analytics AI - History Page
Browse, reload, and delete previous analysis sessions.
"""

import streamlit as st
from datetime import datetime
from modules.analysis_history import AnalysisHistory
from ui.styles import glass_card, gradient_divider


def render_history_page():
    """Render the analysis history page."""

    st.markdown("# 📜 Analysis History")
    st.markdown(
        '<p style="color: #8888aa; font-size: 1.1rem;">'
        "Browse your previous analyses. Click to reload results."
        "</p>",
        unsafe_allow_html=True,
    )

    st.markdown(gradient_divider(), unsafe_allow_html=True)

    history = AnalysisHistory()
    entries = history.list_analyses()

    if not entries:
        st.markdown(
            glass_card(
                "<div style='text-align: center; padding: 40px;'>"
                "<p style='font-size: 3rem; margin: 0;'>📭</p>"
                "<p style='font-size: 1.2rem; color: #8888aa !important; margin-top: 12px;'>"
                "No analysis history yet</p>"
                "<p style='font-size: 0.9rem; color: #666688 !important;'>"
                "Complete an analysis and it will appear here.</p>"
                "</div>"
            ),
            unsafe_allow_html=True,
        )
        return

    st.markdown(f"### 📊 {len(entries)} saved analysis sessions")

    for entry in entries:
        ts = entry["timestamp"]
        try:
            dt = datetime.fromisoformat(ts)
            date_str = dt.strftime("%d %b %Y, %H:%M")
        except Exception:
            date_str = ts[:19]

        lang_flag = "🇮🇩" if entry.get("language") == "indonesian" else "🇬🇧"

        col1, col2, col3 = st.columns([5, 2, 1])

        with col1:
            st.markdown(
                f"""<div class="glass-card" style="padding: 16px; cursor: pointer;">
                    <strong style="color: #c8c8e0 !important; font-size: 1.1rem;">
                        📄 {entry['filename']}
                    </strong><br>
                    <span style="color: #8888aa; font-size: 0.85rem;">
                        {date_str} &nbsp;|&nbsp; {lang_flag} &nbsp;|&nbsp;
                        {entry.get('row_count', '?')} rows × {entry.get('col_count', '?')} cols
                    </span>
                </div>""",
                unsafe_allow_html=True,
            )

        with col2:
            if st.button("🔄 Load", key=f"load_{entry['id']}", use_container_width=True):
                full = history.load_analysis(entry["id"])
                if full:
                    st.session_state.analysis_results = full["results"]
                    st.success(f"✅ Loaded! Go to **🔬 Analysis** in sidebar to view results.")

        with col3:
            if st.button("🗑️", key=f"del_{entry['id']}", use_container_width=True):
                history.delete_analysis(entry["id"])
                st.rerun()

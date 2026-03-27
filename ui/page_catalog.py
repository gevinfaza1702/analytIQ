"""
Universal Analytics AI - Data Catalog Page
Browse, search, and manage all historical datasets.
"""

import streamlit as st
import pandas as pd
from datetime import datetime
from ui.styles import gradient_divider, glass_card


def render_catalog_page():
    """Render the data catalog page."""

    st.markdown("# 🗂️ Data Catalog")
    st.markdown(
        '<p style="color: #8888aa; font-size: 1.1rem;">'
        "Browse, search, and manage all your uploaded datasets."
        "</p>",
        unsafe_allow_html=True,
    )

    st.markdown(gradient_divider(), unsafe_allow_html=True)

    # Initialize catalog in session state
    if "data_catalog" not in st.session_state:
        st.session_state.data_catalog = []

    # Auto-register current data if not already in catalog
    _auto_register()

    catalog = st.session_state.data_catalog

    if not catalog:
        st.info("📭 No datasets in catalog yet. Upload data to get started.")
        return

    # Search bar
    search = st.text_input(
        "🔍 Search datasets...",
        placeholder="Search by name, type, or tags...",
        label_visibility="collapsed",
    )

    # Filter
    filtered = catalog
    if search:
        search_lower = search.lower()
        filtered = [
            c for c in catalog
            if search_lower in c.get("name", "").lower()
            or search_lower in c.get("type", "").lower()
            or any(search_lower in tag.lower() for tag in c.get("tags", []))
        ]

    # Stats overview
    st.markdown("### 📊 Catalog Overview")
    ov_cols = st.columns(4)
    ov_cols[0].metric("📁 Total Datasets", len(catalog))
    ov_cols[1].metric("📊 Tabular", len([c for c in catalog if c.get("type") == "TABULAR"]))
    ov_cols[2].metric("📄 Documents", len([c for c in catalog if c.get("type") == "DOCUMENT"]))
    total_rows = sum(c.get("rows", 0) for c in catalog)
    ov_cols[3].metric("📏 Total Rows", f"{total_rows:,}")

    st.markdown(gradient_divider(), unsafe_allow_html=True)

    # Dataset cards
    st.markdown(f"### 📁 Datasets ({len(filtered)})")

    for i, entry in enumerate(filtered):
        with st.expander(
            f"{'📊' if entry.get('type') == 'TABULAR' else '📄'} "
            f"**{entry['name']}** — {entry.get('rows', '?')} rows × {entry.get('cols', '?')} cols"
        ):
            info_cols = st.columns(3)
            info_cols[0].markdown(f"**Type:** {entry.get('type', 'Unknown')}")
            info_cols[1].markdown(f"**Added:** {entry.get('added', 'Unknown')}")
            info_cols[2].markdown(f"**Size:** {entry.get('rows', 0):,} rows")

            if entry.get("columns"):
                st.caption(f"**Columns:** {', '.join(entry['columns'][:15])}")
                if len(entry.get("columns", [])) > 15:
                    st.caption(f"... and {len(entry['columns']) - 15} more")

            # Tags
            tags = entry.get("tags", [])
            tag_col1, tag_col2 = st.columns([3, 1])
            with tag_col1:
                new_tag = st.text_input(
                    "Add tag", placeholder="e.g. sales, 2024, important",
                    key=f"tag_input_{i}", label_visibility="collapsed",
                )
            with tag_col2:
                if st.button("🏷️ Add Tag", key=f"add_tag_{i}"):
                    if new_tag.strip():
                        entry.setdefault("tags", []).append(new_tag.strip())

            if tags:
                tag_html = " ".join([
                    f"<span style='background: rgba(114,158,255,0.2); padding: 2px 10px; "
                    f"border-radius: 12px; font-size: 0.8rem; color: #729eff;'>{t}</span>"
                    for t in tags
                ])
                st.markdown(tag_html, unsafe_allow_html=True)

            # Load button
            if entry.get("data") is not None and st.button(
                "📥 Load This Dataset", key=f"load_{i}", use_container_width=True
            ):
                st.session_state.combined_df = entry["data"]
                st.session_state.parsed_files = [{"filename": entry["name"], "type": entry.get("type", "TABULAR")}]
                st.success(f"✅ Loaded **{entry['name']}** into workspace!")


def _auto_register():
    """Auto-register current uploaded data to catalog."""
    parsed_files = st.session_state.get("parsed_files", [])
    df = st.session_state.get("combined_df")
    catalog = st.session_state.data_catalog

    for pf in parsed_files:
        name = pf.get("filename", "Unknown")
        # Check if already in catalog
        existing = [c for c in catalog if c.get("name") == name]
        if not existing:
            entry = {
                "name": name,
                "type": pf.get("type", "TABULAR"),
                "added": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "rows": len(df) if df is not None else 0,
                "cols": len(df.columns) if df is not None else 0,
                "columns": df.columns.tolist() if df is not None else [],
                "tags": [],
                "data": df,
            }
            catalog.append(entry)

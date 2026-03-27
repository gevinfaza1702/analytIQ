"""
Universal Analytics AI - Upload Page
Data upload UI with file upload, API connector, and data cleaning.
"""

import os
import streamlit as st
import pandas as pd
from modules.file_parser import auto_parse
from modules.data_manager import DataManager
from modules.data_profiler import profile_dataframe, profile_to_text
from modules.data_cleaner import generate_cleaning_report, auto_clean
from ui.styles import metric_card, glass_card, gradient_divider
from config import ALL_EXTENSIONS, DATA_DIR


def render_upload_page():
    """Render the data upload page."""

    st.markdown("# 📤 Upload Your Data")
    st.markdown(
        '<p style="color: #8888aa; font-size: 1.1rem;">'
        "Upload files, connect to APIs, or import from Google Sheets. "
        "Our AI agents will analyze it autonomously."
        "</p>",
        unsafe_allow_html=True,
    )

    st.markdown(gradient_divider(), unsafe_allow_html=True)

    # ---- Two input methods: File Upload or API Connect ----
    input_tab1, input_tab2 = st.tabs(["📤 Upload File", "📡 Connect API"])

    with input_tab1:
        _render_file_upload()

    with input_tab2:
        _render_api_connector()


# ============================================================
# File Upload Tab
# ============================================================

def _render_file_upload():
    """Render the traditional file upload interface."""
    uploaded_files = st.file_uploader(
        "Drag & drop your files here",
        type=[ext.lstrip(".") for ext in ALL_EXTENSIONS],
        accept_multiple_files=True,
        help="Supported: CSV, XLSX, PDF, DOCX, PPTX",
    )

    if uploaded_files:
        # Detect file change — clear old data if files are different
        current_names = sorted([f.name for f in uploaded_files])
        prev_names = st.session_state.get("_uploaded_file_names", [])
        if current_names != prev_names:
            # Files changed — reset all old state
            for key in [
                "parsed_files", "combined_df", "all_dfs", "document_texts",
                "data_profile", "data_profile_text", "data_manager",
                "analysis_results", "run_analysis", "chat_engine",
                "chat_messages", "rag_engine", "sql_result", "sql_query",
                "pdf_path", "pptx_path", "comparison_text",
            ]:
                st.session_state.pop(key, None)
            st.session_state._uploaded_file_names = current_names

        _process_uploaded_files(uploaded_files)
    else:
        # No files — also clear state
        if st.session_state.get("_uploaded_file_names"):
            for key in [
                "parsed_files", "combined_df", "all_dfs", "document_texts",
                "data_profile", "data_profile_text", "data_manager",
                "analysis_results", "run_analysis", "chat_engine",
                "chat_messages", "rag_engine", "sql_result", "sql_query",
                "pdf_path", "pptx_path", "comparison_text",
            ]:
                st.session_state.pop(key, None)
            st.session_state.pop("_uploaded_file_names", None)

        st.markdown(
            glass_card(
                "<div style='text-align: center; padding: 40px;'>"
                "<p style='font-size: 3rem; margin: 0;'>📊</p>"
                "<p style='font-size: 1.2rem; color: #8888aa !important; margin-top: 12px;'>"
                "Drop your files above to get started</p>"
                "<p style='font-size: 0.9rem; color: #666688 !important;'>"
                "Supported: CSV, Excel, PDF, Word, PowerPoint</p>"
                "</div>"
            ),
            unsafe_allow_html=True,
        )


# ============================================================
# API Connector Tab
# ============================================================

def _render_api_connector():
    """Render the API connector interface for importing data from URLs."""

    source_type = st.selectbox(
        "📡 Source Type",
        ["CSV URL", "JSON API", "Google Sheets"],
        help="Select the type of data source",
    )

    url = st.text_input(
        "🔗 Enter URL",
        placeholder={
            "CSV URL": "https://example.com/data.csv",
            "JSON API": "https://api.example.com/v1/data",
            "Google Sheets": "https://docs.google.com/spreadsheets/d/.../edit",
        }.get(source_type, ""),
    )

    if source_type == "Google Sheets":
        st.caption("⚠️ Make sure the Google Sheet is shared as 'Anyone with the link'")

    if st.button("📥 Fetch Data", type="primary", use_container_width=True) and url.strip():
        from modules.api_connector import fetch_from_url

        type_map = {"CSV URL": "csv", "JSON API": "json", "Google Sheets": "google_sheets"}

        with st.spinner("🔄 Fetching data from URL..."):
            try:
                df, msg = fetch_from_url(url.strip(), type_map[source_type])
                st.success(msg)

                # Store in session state as if uploaded
                _init_session_state()
                parsed = {
                    "filename": f"api_data_{source_type.lower().replace(' ', '_')}",
                    "type": "tabular",
                    "data": df,
                }
                st.session_state.parsed_files = [parsed]
                st.session_state.combined_df = df

                # Profile
                profile = profile_dataframe(df)
                st.session_state.data_profile = profile
                st.session_state.data_profile_text = profile_to_text(profile)

                # Store in SQLite
                dm = DataManager()
                dm.reset()
                dm.store_dataframe(df, "api_data")
                st.session_state.data_manager = dm

                st.dataframe(df.head(20), use_container_width=True)

                # Show cleaning + analysis options
                _render_cleaning_section(df)
                _render_analysis_options([parsed])

            except Exception as e:
                st.error(f"❌ Failed to fetch data: {str(e)}")


# ============================================================
# File Processing
# ============================================================

def _process_uploaded_files(uploaded_files):
    """Process uploaded files, display previews, and offer analysis options."""
    st.markdown(f"### 📁 {len(uploaded_files)} file(s) uploaded")

    _init_session_state()

    parsed_files = []
    combined_dfs = []
    doc_texts = []

    for uploaded_file in uploaded_files:
        file_path = os.path.join(DATA_DIR, uploaded_file.name)
        with open(file_path, "wb") as f:
            f.write(uploaded_file.getbuffer())

        try:
            result = auto_parse(file_path)
            parsed_files.append(result)

            if result["type"] == "tabular":
                combined_dfs.append(result["data"])
            else:
                doc_texts.append(f"[{result['filename']}]\n{result['data']}")

        except Exception as e:
            st.error(f"❌ Error parsing {uploaded_file.name}: {str(e)}")

    # Display file previews
    for pf in parsed_files:
        with st.expander(f"📄 {pf['filename']} ({pf['type'].upper()})", expanded=False):
            if pf["type"] == "tabular":
                df = pf["data"]
                cols = st.columns(4)
                cols[0].markdown(metric_card("Rows", f"{len(df):,}"), unsafe_allow_html=True)
                cols[1].markdown(metric_card("Columns", str(len(df.columns))), unsafe_allow_html=True)
                cols[2].markdown(metric_card("Missing", f"{df.isnull().sum().sum():,}"), unsafe_allow_html=True)
                cols[3].markdown(metric_card("Duplicates", f"{df.duplicated().sum():,}"), unsafe_allow_html=True)

                st.markdown("#### Preview")
                st.dataframe(df.head(20), use_container_width=True)

                with st.expander("Column Types"):
                    dtype_df = pd.DataFrame({
                        "Column": df.columns,
                        "Type": df.dtypes.astype(str).values,
                        "Non-Null": df.count().values,
                        "Unique": [df[col].nunique() for col in df.columns],
                    })
                    st.dataframe(dtype_df, use_container_width=True)
            else:
                text = pf["data"]
                st.text_area(
                    "Extracted Text",
                    value=text[:3000] + ("..." if len(text) > 3000 else ""),
                    height=300,
                    disabled=True,
                )
                st.markdown(metric_card("Characters", f"{len(text):,}"), unsafe_allow_html=True)

    # Store parsed data
    st.session_state.parsed_files = parsed_files
    st.session_state.document_texts = doc_texts

    # Combine tabular data
    if combined_dfs:
        st.session_state.combined_df = combined_dfs[0]
        if len(combined_dfs) > 1:
            st.session_state.all_dfs = combined_dfs

        df = st.session_state.combined_df
        profile = profile_dataframe(df)
        st.session_state.data_profile = profile
        st.session_state.data_profile_text = profile_to_text(profile)

        # Store in SQLite
        dm = DataManager()
        dm.reset()
        for pf in parsed_files:
            if pf["type"] == "tabular":
                table_name = os.path.splitext(pf["filename"])[0]
                dm.store_dataframe(pf["data"], table_name)
        st.session_state.data_manager = dm

    # Auto-index documents into RAG engine
    if doc_texts:
        try:
            from modules.rag_engine import RAGEngine
            rag = RAGEngine()
            texts = [dt.split("\n", 1)[1] if "\n" in dt else dt for dt in doc_texts]
            filenames = [dt.split("\n")[0].strip("[]") for dt in doc_texts]
            rag.add_documents(texts, filenames)
            st.session_state.rag_engine = rag
            st.success(f"🧠 RAG indexed {rag.stats['total_chunks']} chunks from {len(texts)} document(s)")
        except ImportError:
            st.caption("ℹ️ Install `faiss-cpu` and `sentence-transformers` for RAG-powered chat")
        except Exception:
            pass  # RAG is optional, don't block upload

    st.markdown(gradient_divider(), unsafe_allow_html=True)

    # Data cleaning section
    if st.session_state.get("combined_df") is not None:
        _render_cleaning_section(st.session_state.combined_df)

    # Analysis options
    _render_analysis_options(parsed_files)


# ============================================================
# Data Cleaning Section
# ============================================================

def _render_cleaning_section(df: pd.DataFrame):
    """Show data quality report and auto-clean toggle."""
    report = generate_cleaning_report(df)

    if report["total_issues"] > 0:
        severity_colors = {"high": "🔴", "medium": "🟡", "low": "🟢"}

        with st.expander(f"🧹 Data Quality Report — {report['total_issues']} issues found", expanded=False):
            st.text(report["summary"])
            st.markdown("---")

            for issue in report["issues"]:
                sev = severity_colors.get(issue["severity"], "⚪")
                st.markdown(
                    f"{sev} **{issue['type'].upper()}** | `{issue['column']}` — {issue['detail']}"
                )

            # Auto-clean toggle
            st.markdown("---")
            if st.button("🧹 Auto-Clean Data", use_container_width=True):
                cleaned_df, changes = auto_clean(df)
                st.session_state.combined_df = cleaned_df

                # Re-profile
                profile = profile_dataframe(cleaned_df)
                st.session_state.data_profile = profile
                st.session_state.data_profile_text = profile_to_text(profile)

                # Update SQLite
                dm = st.session_state.get("data_manager")
                if dm:
                    dm.reset()
                    dm.store_dataframe(cleaned_df, "cleaned_data")

                st.success("✅ Data cleaned!")
                for change in changes:
                    st.caption(change)
    else:
        st.success("✅ Data quality is good — no issues detected!")


# ============================================================
# Analysis Options
# ============================================================

def _render_analysis_options(parsed_files: list):
    """Render the language selector, compare mode, and start analysis button."""
    st.markdown("### 🚀 Ready to Analyze")
    st.markdown(
        '<p style="color: #8888aa;">'
        "Click below to start the autonomous multi-agent analysis pipeline."
        "</p>",
        unsafe_allow_html=True,
    )

    # Compare mode toggle (only if 2+ tabular files)
    tabular_count = sum(1 for pf in parsed_files if pf["type"] == "tabular")
    if tabular_count >= 2:
        compare_mode = st.toggle(
            "🔀 Compare Mode — compare the first 2 tabular files",
            value=False,
            help="AI agents will highlight differences between your two datasets",
        )
        if compare_mode:
            from modules.data_comparator import compare_dataframes
            tabulars = [pf for pf in parsed_files if pf["type"] == "tabular"]
            comparison_text = compare_dataframes(
                tabulars[0]["data"], tabulars[1]["data"],
                tabulars[0]["filename"], tabulars[1]["filename"],
            )
            st.session_state.comparison_text = comparison_text
            with st.expander("📊 Comparison Preview", expanded=False):
                st.text(comparison_text)
        else:
            st.session_state.comparison_text = ""

    col1, col2 = st.columns(2)
    with col1:
        lang_choice = st.selectbox(
            "🌐 Output Language",
            ["🇬🇧 English", "🇮🇩 Bahasa Indonesia"],
            index=0,
            help="Language for AI agent analysis output",
        )
        st.session_state.output_language = (
            "indonesian" if "Indonesia" in lang_choice else "english"
        )

    with col2:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("🔬 Start Analysis", use_container_width=True, type="primary"):
            st.session_state.run_analysis = True
            st.session_state.current_page = "analysis"
            st.rerun()


# ============================================================
# Helpers
# ============================================================

def _init_session_state():
    """Initialize session state containers if they don't exist."""
    defaults = {
        "parsed_files": [],
        "data_profile_text": "",
        "combined_df": None,
        "document_texts": [],
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val

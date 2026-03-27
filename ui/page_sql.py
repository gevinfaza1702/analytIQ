"""
Universal Analytics AI - SQL Query Interface Page
Interactive SQL editor with NL→SQL AI and direct querying.
"""

import streamlit as st
import pandas as pd
from ui.styles import glass_card, gradient_divider


def render_sql_page():
    """Render the SQL query interface page."""

    st.markdown("# 🗃️ SQL Query Lab")
    st.markdown(
        '<p style="color: #8888aa; font-size: 1.1rem;">'
        "Run SQL queries or ask in natural language — AI generates the SQL for you."
        "</p>",
        unsafe_allow_html=True,
    )

    st.markdown(gradient_divider(), unsafe_allow_html=True)

    dm = st.session_state.get("data_manager")
    if dm is None:
        st.warning("⚠️ Please upload data first on the Upload page.")
        return

    tables = dm.get_table_names()
    if not tables:
        st.info("📭 No tables found. Upload data to create tables automatically.")
        return

    # ---- Schema sidebar ----
    st.markdown("### 📋 Available Tables")

    for table in tables:
        info = dm.get_table_info(table)
        cols_str = ", ".join([f"`{c['column']}` ({c['type']})" for c in info["columns"]])
        with st.expander(f"📄 **{table}** — {info['row_count']} rows"):
            st.markdown(f"**Columns:** {cols_str}")
            sample_df = pd.DataFrame(info["sample_data"])
            if not sample_df.empty:
                st.dataframe(sample_df, use_container_width=True)

    st.markdown(gradient_divider(), unsafe_allow_html=True)

    # ---- NL → SQL ----
    st.markdown("### 🤖 Ask in Natural Language")
    nl_query = st.text_input(
        "Type your question...",
        placeholder='e.g. "Show top 10 rows sorted by goals" or "Average age by team"',
        label_visibility="collapsed",
    )

    if st.button("🔮 Generate SQL", use_container_width=True) and nl_query.strip():
        _generate_sql_from_nl(nl_query, dm, tables)

    st.markdown(gradient_divider(), unsafe_allow_html=True)

    # ---- Quick Actions ----
    st.markdown("### ⚡ Quick Actions")
    quick_cols = st.columns(min(len(tables), 4))
    for i, table in enumerate(tables[:4]):
        with quick_cols[i % len(quick_cols)]:
            if st.button(f"SELECT * FROM {table}", key=f"quick_{table}", use_container_width=True):
                st.session_state.sql_query = f"SELECT * FROM {table} LIMIT 100"

    st.markdown(gradient_divider(), unsafe_allow_html=True)

    # ---- SQL Editor ----
    st.markdown("### ✏️ SQL Editor")

    default_query = st.session_state.get("sql_query", f"SELECT * FROM {tables[0]} LIMIT 10")

    sql_query = st.text_area(
        "Enter your SQL query:",
        value=default_query,
        height=120,
        placeholder="SELECT column1, column2 FROM table_name WHERE condition",
        label_visibility="collapsed",
    )

    col1, col2 = st.columns([1, 4])
    with col1:
        run_clicked = st.button("▶️ Run Query", type="primary", use_container_width=True)

    # ---- Execute Query ----
    if run_clicked and sql_query.strip():
        st.session_state.sql_query = sql_query
        try:
            result_df = dm.query_data(sql_query.strip())
            st.session_state.sql_result = result_df
            _display_results(result_df)
        except Exception as e:
            st.error(f"❌ SQL Error: {str(e)}")
            st.caption("Check your query syntax and table/column names above.")

    elif st.session_state.get("sql_result") is not None:
        _display_results(st.session_state.sql_result)


def _display_results(result_df):
    """Display query results with stats and download."""
    st.markdown(gradient_divider(), unsafe_allow_html=True)
    st.markdown(f"### 📊 Results — {len(result_df)} rows × {len(result_df.columns)} columns")
    st.dataframe(result_df, use_container_width=True, height=400)

    if not result_df.empty:
        numeric_cols = result_df.select_dtypes(include="number").columns
        if len(numeric_cols) > 0:
            with st.expander("📈 Quick Stats"):
                st.dataframe(result_df[numeric_cols].describe(), use_container_width=True)

    csv_data = result_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="📥 Download Results as CSV",
        data=csv_data,
        file_name="query_results.csv",
        mime="text/csv",
        use_container_width=True,
    )


def _generate_sql_from_nl(nl_query: str, dm, tables: list):
    """Use AI to generate SQL from natural language."""
    from langchain_core.messages import HumanMessage, SystemMessage
    from agents.llm_config import get_langchain_llm

    # Build schema context
    schema_parts = []
    for table in tables:
        info = dm.get_table_info(table)
        cols = ", ".join([f"{c['column']} ({c['type']})" for c in info["columns"]])
        schema_parts.append(f"Table '{table}': {cols} ({info['row_count']} rows)")

    schema_text = "\n".join(schema_parts)

    system_prompt = (
        "You are a SQL expert. Convert the user's natural language question into a valid SQLite SQL query. "
        "ONLY output the SQL query, nothing else. No explanation, no markdown code blocks. "
        "Just the raw SQL query.\n\n"
        f"Database schema:\n{schema_text}"
    )

    llm = get_langchain_llm()

    with st.spinner("🤖 Generating SQL..."):
        try:
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=nl_query),
            ]
            response = llm.invoke(messages)
            generated_sql = response.content.strip()

            # Clean up — remove markdown artifacts if any
            generated_sql = generated_sql.replace("```sql", "").replace("```", "").strip()

            st.session_state.sql_query = generated_sql
            st.success(f"✅ Generated SQL:")
            st.code(generated_sql, language="sql")
            st.caption("Click **▶️ Run Query** below to execute it.")
            st.rerun()

        except Exception as e:
            st.error(f"❌ AI SQL generation failed: {str(e)}")

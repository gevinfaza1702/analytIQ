"""
Universal Analytics AI - Database Connector Module
Connect to external databases (PostgreSQL, MySQL, SQLite) and import data.
"""

import pandas as pd
import streamlit as st
from ui.styles import gradient_divider, glass_card


def render_database_page():
    """Render the database connector page."""

    st.markdown("# 🗄️ Database Connector")
    st.markdown(
        '<p style="color: #8888aa; font-size: 1.1rem;">'
        "Connect to external databases and import data for analysis."
        "</p>",
        unsafe_allow_html=True,
    )

    st.markdown(gradient_divider(), unsafe_allow_html=True)

    # Database type selector
    db_type = st.selectbox(
        "🗄️ Database Type",
        ["SQLite", "PostgreSQL", "MySQL"],
        help="Select your database engine.",
    )

    # Connection form
    st.markdown("### 🔗 Connection Details")

    if db_type == "SQLite":
        _render_sqlite_form()
    elif db_type == "PostgreSQL":
        _render_pg_form()
    else:
        _render_mysql_form()


def _render_sqlite_form():
    """SQLite file-based connection."""
    uploaded_db = st.file_uploader("📁 Upload SQLite Database (.db / .sqlite)", type=["db", "sqlite", "sqlite3"])

    if uploaded_db:
        import tempfile, os, sqlite3
        with tempfile.NamedTemporaryFile(delete=False, suffix=".db") as tmp:
            tmp.write(uploaded_db.read())
            tmp_path = tmp.name

        try:
            conn = sqlite3.connect(tmp_path)
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
            tables = [row[0] for row in cursor.fetchall()]

            if tables:
                st.success(f"✅ Connected! Found {len(tables)} tables.")
                selected_table = st.selectbox("📋 Select Table", tables)

                if st.button("📥 Import Table", type="primary", use_container_width=True):
                    df = pd.read_sql_query(f"SELECT * FROM [{selected_table}]", conn)
                    _import_data(df, f"sqlite_{selected_table}")
                    st.success(f"✅ Imported **{selected_table}** — {len(df)} rows × {len(df.columns)} columns")
            else:
                st.warning("No tables found in this database.")

            conn.close()
            os.unlink(tmp_path)
        except Exception as e:
            st.error(f"❌ SQLite error: {str(e)}")


def _render_pg_form():
    """PostgreSQL connection form."""
    col1, col2 = st.columns(2)
    with col1:
        host = st.text_input("🖥️ Host", value="localhost")
        database = st.text_input("🗄️ Database")
        user = st.text_input("👤 Username")
    with col2:
        port = st.text_input("🔌 Port", value="5432")
        password = st.text_input("🔒 Password", type="password")
        schema = st.text_input("📂 Schema", value="public")

    if st.button("🔗 Connect", type="primary", use_container_width=True):
        if not all([host, database, user, password]):
            st.error("❌ Please fill in all connection fields.")
            return

        try:
            from sqlalchemy import create_engine, inspect
            conn_str = f"postgresql://{user}:{password}@{host}:{port}/{database}"
            engine = create_engine(conn_str)

            inspector = inspect(engine)
            tables = inspector.get_table_names(schema=schema)

            if tables:
                st.success(f"✅ Connected to PostgreSQL! Found {len(tables)} tables.")
                st.session_state.db_engine = engine
                st.session_state.db_tables = tables
                st.session_state.db_schema = schema
            else:
                st.warning("No tables found in this schema.")

        except Exception as e:
            st.error(f"❌ PostgreSQL connection failed: {str(e)}")

    # Table import after connection
    if st.session_state.get("db_tables"):
        st.markdown(gradient_divider(), unsafe_allow_html=True)
        st.markdown("### 📋 Available Tables")
        selected = st.selectbox("Select table to import", st.session_state.db_tables)
        if st.button("📥 Import Table", use_container_width=True):
            engine = st.session_state.db_engine
            schema = st.session_state.db_schema
            df = pd.read_sql_table(selected, engine, schema=schema)
            _import_data(df, f"pg_{selected}")
            st.success(f"✅ Imported **{selected}** — {len(df)} rows × {len(df.columns)} columns")


def _render_mysql_form():
    """MySQL connection form."""
    col1, col2 = st.columns(2)
    with col1:
        host = st.text_input("🖥️ Host", value="localhost")
        database = st.text_input("🗄️ Database")
        user = st.text_input("👤 Username")
    with col2:
        port = st.text_input("🔌 Port", value="3306")
        password = st.text_input("🔒 Password", type="password")

    if st.button("🔗 Connect", type="primary", use_container_width=True):
        if not all([host, database, user, password]):
            st.error("❌ Please fill in all connection fields.")
            return

        try:
            from sqlalchemy import create_engine, inspect
            conn_str = f"mysql+pymysql://{user}:{password}@{host}:{port}/{database}"
            engine = create_engine(conn_str)

            inspector = inspect(engine)
            tables = inspector.get_table_names()

            if tables:
                st.success(f"✅ Connected to MySQL! Found {len(tables)} tables.")
                st.session_state.db_engine = engine
                st.session_state.db_tables = tables
                st.session_state.db_schema = None
            else:
                st.warning("No tables found.")

        except Exception as e:
            st.error(f"❌ MySQL connection failed: {str(e)}")

    if st.session_state.get("db_tables"):
        st.markdown(gradient_divider(), unsafe_allow_html=True)
        st.markdown("### 📋 Available Tables")
        selected = st.selectbox("Select table to import", st.session_state.db_tables)
        if st.button("📥 Import Table", use_container_width=True):
            engine = st.session_state.db_engine
            df = pd.read_sql_table(selected, engine)
            _import_data(df, f"mysql_{selected}")
            st.success(f"✅ Imported **{selected}** — {len(df)} rows × {len(df.columns)} columns")


def _import_data(df: pd.DataFrame, table_name: str):
    """Import DataFrame into session state and data manager."""
    st.session_state.combined_df = df

    # Auto-register with data manager
    dm = st.session_state.get("data_manager")
    if dm:
        dm.store_dataframe(df, table_name)

    # Auto-generate profile
    try:
        from modules.data_profiler import profile_dataframe, profile_to_text
        profile = profile_dataframe(df)
        st.session_state.data_profile_text = profile_to_text(profile)
    except Exception:
        pass

    st.session_state.parsed_files = [{"filename": f"db://{table_name}", "type": "TABULAR"}]

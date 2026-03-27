"""
Universal Analytics AI - Data Manager Module
Manages SQLite auto-database creation from uploaded DataFrames,
and provides SQL query execution capabilities.
"""

import os
import sqlite3
import pandas as pd
from config import DATA_DIR


class DataManager:
    """Manages SQLite database creation and queries from uploaded data."""

    def __init__(self, db_name: str = "analytics.db"):
        self.db_path = os.path.join(DATA_DIR, db_name)
        self._ensure_db()

    def _ensure_db(self):
        """Ensure the database file exists."""
        conn = sqlite3.connect(self.db_path)
        conn.close()

    def store_dataframe(self, df: pd.DataFrame, table_name: str, if_exists: str = "replace") -> str:
        """
        Store a pandas DataFrame into SQLite as a table.

        Args:
            df: The DataFrame to store
            table_name: Name of the table to create
            if_exists: 'replace', 'append', or 'fail'

        Returns:
            Confirmation message
        """
        # Sanitize table name
        safe_name = "".join(c if c.isalnum() or c == "_" else "_" for c in table_name)
        safe_name = safe_name[:50]  # limit length

        conn = sqlite3.connect(self.db_path)
        try:
            df.to_sql(safe_name, conn, if_exists=if_exists, index=False)
            row_count = len(df)
            col_count = len(df.columns)
            return f"Table '{safe_name}' created with {row_count} rows and {col_count} columns."
        finally:
            conn.close()

    def query_data(self, sql_query: str) -> pd.DataFrame:
        """Execute a SQL query and return results as DataFrame."""
        conn = sqlite3.connect(self.db_path)
        try:
            result = pd.read_sql_query(sql_query, conn)
            return result
        finally:
            conn.close()

    def get_table_names(self) -> list[str]:
        """Get list of all tables in the database."""
        conn = sqlite3.connect(self.db_path)
        try:
            cursor = conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name;"
            )
            return [row[0] for row in cursor.fetchall()]
        finally:
            conn.close()

    def get_table_info(self, table_name: str) -> dict:
        """
        Get schema and sample data for a specific table.

        Returns:
            dict with 'schema' (list of column info) and 'sample' (first 5 rows as dict)
        """
        conn = sqlite3.connect(self.db_path)
        try:
            # Get schema
            cursor = conn.execute(f"PRAGMA table_info('{table_name}');")
            schema = [
                {"column": row[1], "type": row[2], "nullable": not row[3]}
                for row in cursor.fetchall()
            ]

            # Get sample rows
            sample_df = pd.read_sql_query(
                f"SELECT * FROM '{table_name}' LIMIT 5;", conn
            )

            # Get row count
            cursor = conn.execute(f"SELECT COUNT(*) FROM '{table_name}';")
            row_count = cursor.fetchone()[0]

            return {
                "table_name": table_name,
                "row_count": row_count,
                "columns": schema,
                "sample_data": sample_df.to_dict(orient="records"),
            }
        finally:
            conn.close()

    def get_all_tables_summary(self) -> str:
        """Get a text summary of all tables for LLM context."""
        tables = self.get_table_names()
        if not tables:
            return "No tables in database."

        summaries = []
        for table in tables:
            info = self.get_table_info(table)
            cols = ", ".join([f"{c['column']} ({c['type']})" for c in info["columns"]])
            summaries.append(
                f"Table: {info['table_name']} ({info['row_count']} rows)\n"
                f"  Columns: {cols}"
            )

        return "\n\n".join(summaries)

    def reset(self):
        """Delete the database and create a fresh one."""
        if os.path.exists(self.db_path):
            os.remove(self.db_path)
        self._ensure_db()

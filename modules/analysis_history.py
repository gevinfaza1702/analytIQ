"""
Universal Analytics AI - Analysis History
Persists analysis results to SQLite for later retrieval.
"""

import json
import sqlite3
import os
from datetime import datetime
from config import DATA_DIR


DB_PATH = os.path.join(DATA_DIR, "analysis_history.db")


class AnalysisHistory:
    """Manage analysis history persistence."""

    def __init__(self):
        self.db_path = DB_PATH
        self._init_db()

    def _init_db(self):
        """Create the history table if it doesn't exist."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    filename TEXT NOT NULL,
                    language TEXT DEFAULT 'english',
                    result_json TEXT NOT NULL,
                    data_profile TEXT DEFAULT '',
                    row_count INTEGER DEFAULT 0,
                    col_count INTEGER DEFAULT 0
                )
            """)

    def save_analysis(
        self,
        filename: str,
        results: dict,
        language: str = "english",
        data_profile: str = "",
        row_count: int = 0,
        col_count: int = 0,
    ) -> int:
        """Save an analysis to history. Returns the new entry ID."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                """
                INSERT INTO history (timestamp, filename, language, result_json, data_profile, row_count, col_count)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    datetime.now().isoformat(),
                    filename,
                    language,
                    json.dumps(results, ensure_ascii=False),
                    data_profile,
                    row_count,
                    col_count,
                ),
            )
            return cursor.lastrowid

    def list_analyses(self, limit: int = 50) -> list[dict]:
        """List recent analyses (newest first)."""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute(
                "SELECT id, timestamp, filename, language, row_count, col_count FROM history ORDER BY id DESC LIMIT ?",
                (limit,),
            ).fetchall()
            return [dict(row) for row in rows]

    def load_analysis(self, analysis_id: int) -> dict | None:
        """Load full analysis results by ID."""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            row = conn.execute(
                "SELECT * FROM history WHERE id = ?", (analysis_id,)
            ).fetchone()
            if row:
                data = dict(row)
                data["results"] = json.loads(data.pop("result_json"))
                return data
            return None

    def delete_analysis(self, analysis_id: int):
        """Delete an analysis entry by ID."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("DELETE FROM history WHERE id = ?", (analysis_id,))

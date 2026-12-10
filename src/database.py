import json
import sqlite3
from pathlib import Path
from src import config

DB_PATH = config.BASE_DIR / "mailpilot.db"


def get_connection(db_path: Path = DB_PATH) -> sqlite3.Connection:
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: Path = DB_PATH) -> None:
    with get_connection(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS analyzed_emails (
                email_id TEXT PRIMARY KEY,
                sender TEXT,
                subject TEXT,
                received_at TEXT,
                priority TEXT,
                category TEXT,
                reason TEXT,
                summary TEXT,
                deadline TEXT,
                actions_json TEXT,
                reply_required INTEGER,
                reply_draft TEXT,
                analyzed_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        conn.commit()


def is_already_analyzed(email_id: str, db_path: Path = DB_PATH) -> bool:
    init_db(db_path)
    with get_connection(db_path) as conn:
        row = conn.execute(
            "SELECT 1 FROM analyzed_emails WHERE email_id = ?", (email_id,)
        ).fetchone()
        return row is not None


def save_analysis(email: dict, analysis: dict, db_path: Path = DB_PATH) -> None:
    init_db(db_path)
    with get_connection(db_path) as conn:
        conn.execute(
            """
            INSERT OR REPLACE INTO analyzed_emails (
                email_id, sender, subject, received_at, priority, category,
                reason, summary, deadline, actions_json, reply_required, reply_draft
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                email.get("id", ""),
                email.get("sender", ""),
                email.get("subject", ""),
                email.get("received_at", ""),
                analysis.get("priority", "일반"),
                analysis.get("category", "일반"),
                analysis.get("reason", ""),
                analysis.get("summary", ""),
                analysis.get("deadline"),
                json.dumps(analysis.get("action_required", []), ensure_ascii=False),
                1 if analysis.get("reply_required") else 0,
                analysis.get("reply_draft", ""),
            ),
        )
        conn.commit()


def fetch_all_analyses(db_path: Path = DB_PATH) -> list[dict]:
    init_db(db_path)
    with get_connection(db_path) as conn:
        rows = conn.execute(
            "SELECT * FROM analyzed_emails ORDER BY received_at DESC, email_id ASC"
        ).fetchall()
        results = []
        for r in rows:
            item = dict(r)
            item["action_required"] = json.loads(item.pop("actions_json") or "[]")
            item["reply_required"] = bool(item.get("reply_required"))
            results.append(item)
        return results
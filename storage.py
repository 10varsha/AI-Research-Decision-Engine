from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from schemas import AnalysisResponse, RecentRun

DB_PATH = Path("data") / "runs.db"


def _connect() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(DB_PATH)


def init_db() -> None:
    with _connect() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS runs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                question TEXT NOT NULL,
                decision_verdict TEXT NOT NULL,
                response_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.commit()


def save_run(response: AnalysisResponse) -> None:
    with _connect() as conn:
        conn.execute(
            """
            INSERT INTO runs (question, decision_verdict, response_json, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (
                response.input_summary.question,
                response.decision.verdict,
                json.dumps(response.model_dump()),
                response.steps[-1].completed_at,
            ),
        )
        conn.commit()


def get_recent_runs(limit: int = 5) -> list[RecentRun]:
    with _connect() as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            """
            SELECT id, question, decision_verdict, created_at
            FROM runs
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()

    return [RecentRun.model_validate(dict(row)) for row in rows]

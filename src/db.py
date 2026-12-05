"""SQLite persistence layer for ScamShield 360.

All dashboard metrics, history, interventions, trusted contacts, simulator scores,
and evidence locker records come directly from real SQLite queries.
"""

from __future__ import annotations

import hashlib
import json
import sqlite3
import tempfile
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator

from src.config import DB_PATH, EVIDENCE_DIR, ensure_directories


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


@contextmanager
def get_connection(db_path: Path | None = None) -> Iterator[sqlite3.Connection]:
    ensure_directories()
    target = db_path or DB_PATH
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(str(target), check_same_thread=False)
    except (OSError, sqlite3.OperationalError):
        fallback_dir = Path(tempfile.gettempdir()) / "scamshield_360_data"
        fallback_dir.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(str(fallback_dir / "scamshield.db"), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db(db_path: Path | None = None) -> None:
    """Create tables if they do not exist."""
    with get_connection(db_path) as conn:
        cur = conn.cursor()
        cur.executescript(
            """
            CREATE TABLE IF NOT EXISTS analyses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                feature_type TEXT NOT NULL,
                input_preview TEXT NOT NULL,
                risk_level TEXT NOT NULL,
                manipulation_score INTEGER NOT NULL DEFAULT 0,
                pattern_count INTEGER NOT NULL DEFAULT 0,
                tactics_json TEXT NOT NULL DEFAULT '[]',
                highlighted_phrases_json TEXT NOT NULL DEFAULT '[]',
                summary TEXT NOT NULL DEFAULT '',
                report_json TEXT NOT NULL DEFAULT '{}',
                analysis_mode TEXT NOT NULL DEFAULT 'gemini',
                language TEXT NOT NULL DEFAULT 'en',
                is_saved_report INTEGER NOT NULL DEFAULT 1
            );

            CREATE TABLE IF NOT EXISTS interventions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                completed_at TEXT,
                scenario_title TEXT NOT NULL,
                current_step INTEGER NOT NULL DEFAULT 1,
                completed_steps_json TEXT NOT NULL DEFAULT '[]',
                status TEXT NOT NULL DEFAULT 'in_progress',
                trusted_contact_name TEXT DEFAULT '',
                notes TEXT DEFAULT ''
            );

            CREATE TABLE IF NOT EXISTS evidence_locker (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                title TEXT NOT NULL,
                category TEXT NOT NULL,
                platform TEXT DEFAULT '',
                transaction_id TEXT DEFAULT '',
                amount_inr TEXT DEFAULT '',
                notes TEXT DEFAULT '',
                file_path TEXT DEFAULT '',
                original_filename TEXT DEFAULT '',
                mime_type TEXT DEFAULT '',
                sha256_hash TEXT DEFAULT '',
                analysis_id INTEGER
            );

            CREATE TABLE IF NOT EXISTS trusted_contacts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                name TEXT NOT NULL,
                relationship TEXT NOT NULL,
                phone TEXT NOT NULL,
                verification_question TEXT DEFAULT '',
                verification_hint TEXT DEFAULT '',
                is_primary INTEGER NOT NULL DEFAULT 0
            );

            CREATE TABLE IF NOT EXISTS simulator_attempts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                scenario_id TEXT NOT NULL,
                scenario_title TEXT NOT NULL,
                user_choice TEXT NOT NULL,
                was_safe INTEGER NOT NULL,
                points INTEGER NOT NULL DEFAULT 0
            );

            CREATE TABLE IF NOT EXISTS app_settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );
            """
        )

        # Default settings if absent
        defaults = {
            "elderly_mode": "false",
            "language": "en",
            "gemini_model": "gemini-3.5-flash",
        }
        for k, v in defaults.items():
            cur.execute(
                "INSERT OR IGNORE INTO app_settings (key, value) VALUES (?, ?)",
                (k, v),
            )
        cur.execute(
            "UPDATE app_settings SET value = 'gemini-3.5-flash' WHERE key = 'gemini_model' AND value IN ('gemini-2.5-flash', 'gemini-2.0-flash')"
        )


def get_setting(key: str, default: str = "", db_path: Path | None = None) -> str:
    with get_connection(db_path) as conn:
        row = conn.execute(
            "SELECT value FROM app_settings WHERE key = ?", (key,)
        ).fetchone()
        return row["value"] if row else default


def set_setting(key: str, value: str, db_path: Path | None = None) -> None:
    with get_connection(db_path) as conn:
        conn.execute(
            """
            INSERT INTO app_settings (key, value) VALUES (?, ?)
            ON CONFLICT(key) DO UPDATE SET value = excluded.value
            """,
            (key, value),
        )


def save_analysis(
    feature_type: str,
    input_preview: str,
    risk_level: str,
    manipulation_score: int,
    tactics: list[str],
    highlighted_phrases: list[str],
    summary: str,
    report: dict[str, Any],
    analysis_mode: str = "gemini",
    language: str = "en",
    is_saved_report: bool = True,
    db_path: Path | None = None,
) -> int:
    """Persist an analysis result and return its row ID."""
    pattern_count = len(tactics) if tactics else len(highlighted_phrases)
    with get_connection(db_path) as conn:
        cur = conn.execute(
            """
            INSERT INTO analyses (
                created_at, feature_type, input_preview, risk_level,
                manipulation_score, pattern_count, tactics_json,
                highlighted_phrases_json, summary, report_json,
                analysis_mode, language, is_saved_report
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                _utc_now_iso(),
                feature_type,
                input_preview[:300],
                risk_level,
                int(max(0, min(100, manipulation_score))),
                int(pattern_count),
                json.dumps(tactics, ensure_ascii=False),
                json.dumps(highlighted_phrases, ensure_ascii=False),
                summary,
                json.dumps(report, ensure_ascii=False),
                analysis_mode,
                language,
                1 if is_saved_report else 0,
            ),
        )
        return int(cur.lastrowid)


def list_analyses(
    feature_type: str | None = None,
    risk_level: str | None = None,
    limit: int = 100,
    db_path: Path | None = None,
) -> list[dict[str, Any]]:
    query = "SELECT * FROM analyses WHERE 1=1"
    params: list[Any] = []
    if feature_type and feature_type != "All":
        query += " AND feature_type = ?"
        params.append(feature_type)
    if risk_level and risk_level != "All":
        query += " AND risk_level = ?"
        params.append(risk_level)
    query += " ORDER BY id DESC LIMIT ?"
    params.append(limit)

    with get_connection(db_path) as conn:
        rows = conn.execute(query, params).fetchall()

    results: list[dict[str, Any]] = []
    for r in rows:
        item = dict(r)
        item["tactics"] = json.loads(item.pop("tactics_json") or "[]")
        item["highlighted_phrases"] = json.loads(
            item.pop("highlighted_phrases_json") or "[]"
        )
        item["report"] = json.loads(item.pop("report_json") or "{}")
        results.append(item)
    return results


def delete_analysis(analysis_id: int, db_path: Path | None = None) -> bool:
    with get_connection(db_path) as conn:
        cur = conn.execute("DELETE FROM analyses WHERE id = ?", (analysis_id,))
        return cur.rowcount > 0


def clear_all_analyses(db_path: Path | None = None) -> int:
    with get_connection(db_path) as conn:
        cur = conn.execute("DELETE FROM analyses")
        return cur.rowcount


def save_intervention(
    scenario_title: str,
    completed_steps: list[int],
    status: str = "completed",
    trusted_contact_name: str = "",
    notes: str = "",
    db_path: Path | None = None,
) -> int:
    now = _utc_now_iso()
    completed_at = now if status == "completed" else None
    with get_connection(db_path) as conn:
        cur = conn.execute(
            """
            INSERT INTO interventions (
                created_at, completed_at, scenario_title, current_step,
                completed_steps_json, status, trusted_contact_name, notes
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                now,
                completed_at,
                scenario_title,
                max(completed_steps) if completed_steps else 1,
                json.dumps(completed_steps),
                status,
                trusted_contact_name,
                notes,
            ),
        )
        return int(cur.lastrowid)


def list_interventions(limit: int = 50, db_path: Path | None = None) -> list[dict[str, Any]]:
    with get_connection(db_path) as conn:
        rows = conn.execute(
            "SELECT * FROM interventions ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
    out = []
    for r in rows:
        item = dict(r)
        item["completed_steps"] = json.loads(item.pop("completed_steps_json") or "[]")
        out.append(item)
    return out


def save_evidence(
    title: str,
    category: str,
    platform: str = "",
    transaction_id: str = "",
    amount_inr: str = "",
    notes: str = "",
    file_bytes: bytes | None = None,
    original_filename: str = "",
    mime_type: str = "",
    analysis_id: int | None = None,
    evidence_dir: Path | None = None,
    db_path: Path | None = None,
) -> int:
    """Save an evidence item (and optional file bytes) with SHA-256 hash."""
    target_dir = evidence_dir or EVIDENCE_DIR
    try:
        target_dir.mkdir(parents=True, exist_ok=True)
    except OSError:
        target_dir = Path(tempfile.gettempdir()) / "scamshield_360_data" / "evidence"
        target_dir.mkdir(parents=True, exist_ok=True)

    stored_path = ""
    sha256_hash = ""
    if file_bytes:
        sha256_hash = hashlib.sha256(file_bytes).hexdigest()
        suffix = Path(original_filename).suffix if original_filename else ""
        safe_name = f"{uuid.uuid4().hex}{suffix}"
        dest = target_dir / safe_name
        dest.write_bytes(file_bytes)
        stored_path = str(dest)
    elif notes or transaction_id:
        payload = f"{title}|{transaction_id}|{amount_inr}|{notes}".encode("utf-8")
        sha256_hash = hashlib.sha256(payload).hexdigest()

    with get_connection(db_path) as conn:
        cur = conn.execute(
            """
            INSERT INTO evidence_locker (
                created_at, title, category, platform, transaction_id,
                amount_inr, notes, file_path, original_filename,
                mime_type, sha256_hash, analysis_id
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                _utc_now_iso(),
                title.strip(),
                category,
                platform.strip(),
                transaction_id.strip(),
                amount_inr.strip(),
                notes.strip(),
                stored_path,
                original_filename,
                mime_type,
                sha256_hash,
                analysis_id,
            ),
        )
        return int(cur.lastrowid)


def list_evidence(db_path: Path | None = None) -> list[dict[str, Any]]:
    with get_connection(db_path) as conn:
        rows = conn.execute(
            "SELECT * FROM evidence_locker ORDER BY id DESC"
        ).fetchall()
    return [dict(r) for r in rows]


def delete_evidence(evidence_id: int, db_path: Path | None = None) -> bool:
    """Delete an evidence record AND permanently remove any stored file from disk."""
    with get_connection(db_path) as conn:
        row = conn.execute(
            "SELECT file_path FROM evidence_locker WHERE id = ?", (evidence_id,)
        ).fetchone()
        if not row:
            return False
        file_path = row["file_path"]
        conn.execute("DELETE FROM evidence_locker WHERE id = ?", (evidence_id,))

    if file_path:
        p = Path(file_path)
        if p.exists() and p.is_file():
            try:
                p.unlink()
            except OSError:
                pass
    return True


def add_trusted_contact(
    name: str,
    relationship: str,
    phone: str,
    verification_question: str = "",
    verification_hint: str = "",
    is_primary: bool = False,
    db_path: Path | None = None,
) -> int:
    with get_connection(db_path) as conn:
        if is_primary:
            conn.execute("UPDATE trusted_contacts SET is_primary = 0")
        cur = conn.execute(
            """
            INSERT INTO trusted_contacts (
                created_at, name, relationship, phone,
                verification_question, verification_hint, is_primary
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                _utc_now_iso(),
                name.strip(),
                relationship.strip(),
                phone.strip(),
                verification_question.strip(),
                verification_hint.strip(),
                1 if is_primary else 0,
            ),
        )
        return int(cur.lastrowid)


def list_trusted_contacts(db_path: Path | None = None) -> list[dict[str, Any]]:
    with get_connection(db_path) as conn:
        rows = conn.execute(
            "SELECT * FROM trusted_contacts ORDER BY is_primary DESC, id DESC"
        ).fetchall()
    return [dict(r) for r in rows]


def delete_trusted_contact(contact_id: int, db_path: Path | None = None) -> bool:
    with get_connection(db_path) as conn:
        cur = conn.execute("DELETE FROM trusted_contacts WHERE id = ?", (contact_id,))
        return cur.rowcount > 0


def save_simulator_attempt(
    scenario_id: str,
    scenario_title: str,
    user_choice: str,
    was_safe: bool,
    points: int,
    db_path: Path | None = None,
) -> int:
    with get_connection(db_path) as conn:
        cur = conn.execute(
            """
            INSERT INTO simulator_attempts (
                created_at, scenario_id, scenario_title,
                user_choice, was_safe, points
            ) VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                _utc_now_iso(),
                scenario_id,
                scenario_title,
                user_choice,
                1 if was_safe else 0,
                int(points),
            ),
        )
        return int(cur.lastrowid)


def get_simulator_stats(db_path: Path | None = None) -> dict[str, int]:
    with get_connection(db_path) as conn:
        row = conn.execute(
            """
            SELECT
                COUNT(*) AS attempts,
                COALESCE(SUM(was_safe), 0) AS safe_choices,
                COALESCE(SUM(points), 0) AS total_points
            FROM simulator_attempts
            """
        ).fetchone()
    return {
        "attempts": int(row["attempts"]),
        "safe_choices": int(row["safe_choices"]),
        "total_points": int(row["total_points"]),
    }


def get_dashboard_stats(db_path: Path | None = None) -> dict[str, Any]:
    """Return strictly real statistics computed from SQLite tables."""
    with get_connection(db_path) as conn:
        analyses_row = conn.execute(
            """
            SELECT
                COUNT(*) AS messages_analysed,
                COALESCE(SUM(pattern_count), 0) AS suspicious_patterns_detected,
                COALESCE(SUM(is_saved_report), 0) AS reports_saved
            FROM analyses
            """
        ).fetchone()

        interventions_row = conn.execute(
            """
            SELECT COUNT(*) AS safety_interventions_completed
            FROM interventions
            WHERE status = 'completed'
            """
        ).fetchone()

        evidence_row = conn.execute(
            "SELECT COUNT(*) AS evidence_items FROM evidence_locker"
        ).fetchone()

        contacts_row = conn.execute(
            "SELECT COUNT(*) AS trusted_contacts FROM trusted_contacts"
        ).fetchone()

        risk_rows = conn.execute(
            """
            SELECT risk_level, COUNT(*) AS count
            FROM analyses
            GROUP BY risk_level
            """
        ).fetchall()

        feature_rows = conn.execute(
            """
            SELECT feature_type, COUNT(*) AS count
            FROM analyses
            GROUP BY feature_type
            """
        ).fetchall()

    return {
        "messages_analysed": int(analyses_row["messages_analysed"]),
        "suspicious_patterns_detected": int(
            analyses_row["suspicious_patterns_detected"]
        ),
        "safety_interventions_completed": int(
            interventions_row["safety_interventions_completed"]
        ),
        "reports_saved": int(analyses_row["reports_saved"]),
        "evidence_items": int(evidence_row["evidence_items"]),
        "trusted_contacts": int(contacts_row["trusted_contacts"]),
        "risk_breakdown": {r["risk_level"]: int(r["count"]) for r in risk_rows},
        "feature_breakdown": {r["feature_type"]: int(r["count"]) for r in feature_rows},
    }

"""SQLite database layer and schema initialization."""

import csv
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from typing import Iterator

from config import CSV_LOG_PATH, DB_PATH


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def current_month_key() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m")


@contextmanager
def get_db() -> Iterator[sqlite3.Connection]:
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db() -> None:
    with get_db() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS characters (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                version INTEGER NOT NULL DEFAULT 1,
                physical_description TEXT NOT NULL,
                face_refs_json TEXT NOT NULL DEFAULT '[]',
                front_ref TEXT DEFAULT '',
                profile_ref TEXT DEFAULT '',
                full_body_ref TEXT DEFAULT '',
                clothing_configs_json TEXT NOT NULL DEFAULT '{}',
                voice_profile_json TEXT NOT NULL DEFAULT '{}',
                approved_assets_json TEXT NOT NULL DEFAULT '[]',
                is_approved INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS environments (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                description TEXT NOT NULL,
                image_path TEXT DEFAULT '',
                is_approved INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS films (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                project_bible_json TEXT NOT NULL DEFAULT '{}',
                screenplay TEXT NOT NULL DEFAULT '',
                budget_usd REAL NOT NULL DEFAULT 15.0,
                spent_usd REAL NOT NULL DEFAULT 0.0,
                aspect_ratio TEXT NOT NULL DEFAULT '16:9',
                status TEXT NOT NULL DEFAULT 'planning',
                final_render_path TEXT DEFAULT '',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS scenes (
                id TEXT PRIMARY KEY,
                film_id TEXT NOT NULL,
                scene_number INTEGER NOT NULL,
                title TEXT NOT NULL,
                description TEXT NOT NULL DEFAULT '',
                environment_id TEXT DEFAULT '',
                storyboard_image TEXT DEFAULT '',
                budget_usd REAL NOT NULL DEFAULT 3.0,
                spent_usd REAL NOT NULL DEFAULT 0.0,
                status TEXT NOT NULL DEFAULT 'planned',
                is_approved INTEGER NOT NULL DEFAULT 0,
                manifest_path TEXT DEFAULT '',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                FOREIGN KEY (film_id) REFERENCES films(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS shots (
                id TEXT PRIMARY KEY,
                scene_id TEXT NOT NULL,
                film_id TEXT NOT NULL,
                shot_number INTEGER NOT NULL,
                prompt TEXT NOT NULL,
                character_ids_json TEXT NOT NULL DEFAULT '[]',
                provider TEXT NOT NULL DEFAULT 'fal_minimax_h3_max',
                resolution TEXT NOT NULL DEFAULT '768P',
                duration_sec INTEGER NOT NULL DEFAULT 5,
                aspect_ratio TEXT NOT NULL DEFAULT '16:9',
                reference_images_json TEXT NOT NULL DEFAULT '[]',
                reference_video_url TEXT DEFAULT '',
                reference_audio_url TEXT DEFAULT '',
                enable_audio INTEGER NOT NULL DEFAULT 0,
                is_hero_shot INTEGER NOT NULL DEFAULT 0,
                is_static_local INTEGER NOT NULL DEFAULT 0,
                estimated_cost_usd REAL NOT NULL DEFAULT 0.0,
                actual_cost_usd REAL NOT NULL DEFAULT 0.0,
                retry_count INTEGER NOT NULL DEFAULT 0,
                max_retries INTEGER NOT NULL DEFAULT 1,
                requires_approval INTEGER NOT NULL DEFAULT 0,
                approved_by_user INTEGER NOT NULL DEFAULT 0,
                status TEXT NOT NULL DEFAULT 'planned',
                provider_job_id TEXT DEFAULT '',
                was_billed INTEGER NOT NULL DEFAULT 0,
                output_path TEXT DEFAULT '',
                error_message TEXT DEFAULT '',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                FOREIGN KEY (scene_id) REFERENCES scenes(id) ON DELETE CASCADE,
                FOREIGN KEY (film_id) REFERENCES films(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS series (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                season_number INTEGER NOT NULL DEFAULT 1,
                main_character_id TEXT NOT NULL,
                world_bible_json TEXT NOT NULL DEFAULT '{}',
                status TEXT NOT NULL DEFAULT 'active',
                compiled_movie_path TEXT DEFAULT '',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS episodes (
                id TEXT PRIMARY KEY,
                series_id TEXT NOT NULL,
                film_id TEXT DEFAULT '',
                episode_number INTEGER NOT NULL,
                title TEXT NOT NULL,
                moral_theme TEXT NOT NULL DEFAULT '',
                companion_name TEXT NOT NULL DEFAULT '',
                bridge_from_prev TEXT NOT NULL DEFAULT '',
                bridge_to_next TEXT NOT NULL DEFAULT '',
                daily_pack_path TEXT DEFAULT '',
                short_render_path TEXT DEFAULT '',
                status TEXT NOT NULL DEFAULT 'planned',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                FOREIGN KEY (series_id) REFERENCES series(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS spending_ledger (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                month_key TEXT NOT NULL,
                film_id TEXT DEFAULT '',
                scene_id TEXT DEFAULT '',
                shot_id TEXT DEFAULT '',
                provider TEXT NOT NULL,
                operation TEXT NOT NULL,
                estimated_usd REAL NOT NULL DEFAULT 0.0,
                actual_usd REAL NOT NULL DEFAULT 0.0,
                was_billed INTEGER NOT NULL DEFAULT 0,
                is_mock INTEGER NOT NULL DEFAULT 1,
                notes TEXT DEFAULT '',
                created_at TEXT NOT NULL
            );
            """
        )

        # Non-destructive continuity column migrations on shots
        existing_cols = {r[1] for r in conn.execute("PRAGMA table_info(shots)").fetchall()}
        for col, col_def in [
            ("start_state", "TEXT DEFAULT ''"),
            ("end_state", "TEXT DEFAULT ''"),
            ("camera_motion", "TEXT DEFAULT ''"),
            ("lighting_lock", "TEXT DEFAULT ''"),
            ("audio_cue", "TEXT DEFAULT ''"),
            ("last_frame_path", "TEXT DEFAULT ''"),
        ]:
            if col not in existing_cols:
                conn.execute(f"ALTER TABLE shots ADD COLUMN {col} {col_def}")

    if not CSV_LOG_PATH.exists():
        with open(CSV_LOG_PATH, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(
                [
                    "timestamp",
                    "month_key",
                    "film_id",
                    "scene_id",
                    "shot_id",
                    "provider",
                    "operation",
                    "estimated_usd",
                    "actual_usd",
                    "was_billed",
                    "is_mock",
                    "status",
                    "notes",
                ]
            )


def append_csv_log(
    *,
    film_id: str,
    scene_id: str,
    shot_id: str,
    provider: str,
    operation: str,
    estimated_usd: float,
    actual_usd: float,
    was_billed: bool,
    is_mock: bool,
    status: str,
    notes: str = "",
) -> None:
    with open(CSV_LOG_PATH, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(
            [
                utc_now(),
                current_month_key(),
                film_id,
                scene_id,
                shot_id,
                provider,
                operation,
                f"{estimated_usd:.4f}",
                f"{actual_usd:.4f}",
                int(was_billed),
                int(is_mock),
                status,
                notes,
            ]
        )

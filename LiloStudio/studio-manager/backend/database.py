"""SQLite database layer for Lilo Studio Manager.

Implements the canonical entities from the Lilo Studio Production Blueprint:
projects, prompt_templates, episodes, acts, scenes, characters, environments,
objects, assets, scene_references, scene_prompt_versions, generations,
reviews, continuity_notes, exports, shorts.
"""

from contextlib import contextmanager
import json
import sqlite3
from datetime import datetime, timezone
from typing import Any, Generator

from config import DB_PATH


def utcnow() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(str(DB_PATH), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.execute("PRAGMA journal_mode = WAL;")
    return conn


@contextmanager
def db_session() -> Generator[sqlite3.Connection, None, None]:
    conn = get_connection()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS projects (
    id TEXT PRIMARY KEY,
    slug TEXT UNIQUE NOT NULL,
    name TEXT NOT NULL,
    description TEXT DEFAULT '',
    language_policy TEXT DEFAULT 'English prompts / Albanian dialogue',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS prompt_templates (
    id TEXT PRIMARY KEY,
    project_id TEXT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    version INTEGER NOT NULL DEFAULT 1,
    content TEXT NOT NULL,
    is_active INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS characters (
    id TEXT PRIMARY KEY,
    project_id TEXT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    role TEXT DEFAULT '',
    canonical_appearance TEXT DEFAULT '',
    identity_rules TEXT DEFAULT '',
    story_state_rules TEXT DEFAULT '',
    version INTEGER NOT NULL DEFAULT 1,
    status TEXT NOT NULL DEFAULT 'approved',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS environments (
    id TEXT PRIMARY KEY,
    project_id TEXT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    description TEXT DEFAULT '',
    lighting_palette TEXT DEFAULT '',
    variants_json TEXT DEFAULT '[]',
    version INTEGER NOT NULL DEFAULT 1,
    status TEXT NOT NULL DEFAULT 'approved',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS objects (
    id TEXT PRIMARY KEY,
    project_id TEXT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    story_use TEXT DEFAULT '',
    state_rules TEXT DEFAULT '',
    version INTEGER NOT NULL DEFAULT 1,
    status TEXT NOT NULL DEFAULT 'approved',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS assets (
    id TEXT PRIMARY KEY,
    project_id TEXT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    entity_type TEXT NOT NULL,   -- character, environment, object, world_style, continuity
    entity_id TEXT NOT NULL,
    label TEXT NOT NULL,
    file_path TEXT NOT NULL,
    mime_type TEXT DEFAULT 'image/jpeg',
    version INTEGER NOT NULL DEFAULT 1,
    is_approved INTEGER NOT NULL DEFAULT 1,
    notes TEXT DEFAULT '',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS episodes (
    id TEXT PRIMARY KEY,
    project_id TEXT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    episode_number INTEGER NOT NULL,
    title TEXT NOT NULL,
    premise TEXT DEFAULT '',
    aspect_ratio TEXT DEFAULT '16:9',
    target_clip_seconds REAL DEFAULT 8.0,
    planned_scene_count INTEGER DEFAULT 45,
    status TEXT NOT NULL DEFAULT 'in_production',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS acts (
    id TEXT PRIMARY KEY,
    episode_id TEXT NOT NULL REFERENCES episodes(id) ON DELETE CASCADE,
    act_number INTEGER NOT NULL,
    title TEXT NOT NULL,
    story_function TEXT DEFAULT '',
    start_scene INTEGER NOT NULL,
    end_scene INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS scenes (
    id TEXT PRIMARY KEY,           -- e.g. EP001_SC001
    episode_id TEXT NOT NULL REFERENCES episodes(id) ON DELETE CASCADE,
    act_number INTEGER NOT NULL DEFAULT 1,
    scene_number INTEGER NOT NULL,
    title TEXT NOT NULL,
    duration_seconds REAL NOT NULL DEFAULT 8.0,
    aspect_ratio TEXT NOT NULL DEFAULT '16:9',
    source_description TEXT DEFAULT '',
    video_prompt TEXT DEFAULT '',
    camera_direction TEXT DEFAULT '',
    audio_direction TEXT DEFAULT '',
    ending_frame_note TEXT DEFAULT '',
    dialogue_albanian TEXT DEFAULT '',
    dialogue_english TEXT DEFAULT '',
    characters_json TEXT DEFAULT '[]',
    environment_id TEXT DEFAULT '',
    objects_json TEXT DEFAULT '[]',
    continuity_in TEXT DEFAULT '',
    continuity_out TEXT DEFAULT '',
    continuity_frame_path TEXT DEFAULT '',
    flow_prompt_version INTEGER NOT NULL DEFAULT 1,
    status TEXT NOT NULL DEFAULT 'planned',
    selected_generation_id TEXT DEFAULT NULL,
    approved_generation_id TEXT DEFAULT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    UNIQUE(episode_id, scene_number)
);

CREATE TABLE IF NOT EXISTS scene_prompt_versions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    scene_id TEXT NOT NULL REFERENCES scenes(id) ON DELETE CASCADE,
    version INTEGER NOT NULL,
    video_prompt TEXT NOT NULL,
    camera_direction TEXT DEFAULT '',
    audio_direction TEXT DEFAULT '',
    ending_frame_note TEXT DEFAULT '',
    dialogue_albanian TEXT DEFAULT '',
    notes TEXT DEFAULT '',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS generations (
    id TEXT PRIMARY KEY,
    scene_id TEXT NOT NULL REFERENCES scenes(id) ON DELETE CASCADE,
    take_number INTEGER NOT NULL,
    file_path TEXT NOT NULL,
    original_filename TEXT NOT NULL,
    prompt_version INTEGER NOT NULL DEFAULT 1,
    duration_seconds REAL DEFAULT 8.0,
    width INTEGER DEFAULT 1280,
    height INTEGER DEFAULT 720,
    fps REAL DEFAULT 24.0,
    lufs REAL DEFAULT NULL,
    status TEXT NOT NULL DEFAULT 'generated',  -- generated, candidate, selected, approved, rejected, archived
    notes TEXT DEFAULT '',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS reviews (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    scene_id TEXT NOT NULL REFERENCES scenes(id) ON DELETE CASCADE,
    generation_id TEXT REFERENCES generations(id) ON DELETE SET NULL,
    decision TEXT NOT NULL,   -- approved, rejected, regenerate, note
    checklist_json TEXT DEFAULT '{}',
    notes TEXT DEFAULT '',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS exports (
    id TEXT PRIMARY KEY,
    episode_id TEXT NOT NULL REFERENCES episodes(id) ON DELETE CASCADE,
    export_type TEXT NOT NULL DEFAULT 'episode_16x9',
    file_path TEXT NOT NULL,
    duration_seconds REAL DEFAULT 0,
    file_size_bytes INTEGER DEFAULT 0,
    lufs REAL DEFAULT NULL,
    transition_seconds REAL DEFAULT 0.6,
    scene_count INTEGER DEFAULT 0,
    status TEXT NOT NULL DEFAULT 'completed',
    notes TEXT DEFAULT '',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS shorts (
    id TEXT PRIMARY KEY,
    episode_id TEXT NOT NULL REFERENCES episodes(id) ON DELETE CASCADE,
    title TEXT NOT NULL,
    source_scenes_json TEXT DEFAULT '[]',
    file_path TEXT DEFAULT '',
    duration_seconds REAL DEFAULT 0,
    status TEXT NOT NULL DEFAULT 'planned',
    notes TEXT DEFAULT '',
    created_at TEXT NOT NULL
);
"""


def init_db() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with db_session() as conn:
        conn.executescript(SCHEMA_SQL)


def row_to_dict(row: sqlite3.Row | None) -> dict[str, Any] | None:
    if row is None:
        return None
    d = dict(row)
    for key in list(d.keys()):
        if key.endswith("_json") and isinstance(d[key], str):
            try:
                d[key[:-5]] = json.loads(d[key])
            except json.JSONDecodeError:
                d[key[:-5]] = []
    return d

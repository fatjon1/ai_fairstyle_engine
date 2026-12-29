"""Character Library & Reusable Environment Asset Management."""

import json
import uuid
from typing import Any, Dict, List, Optional

from database import get_db, utc_now
from schemas import CharacterCreate, EnvironmentCreate


def _row_to_character(row) -> Dict[str, Any]:
    return {
        "id": row["id"],
        "name": row["name"],
        "version": row["version"],
        "physical_description": row["physical_description"],
        "face_refs": json.loads(row["face_refs_json"]),
        "front_ref": row["front_ref"],
        "profile_ref": row["profile_ref"],
        "full_body_ref": row["full_body_ref"],
        "clothing_configs": json.loads(row["clothing_configs_json"]),
        "voice_profile": json.loads(row["voice_profile_json"]),
        "approved_assets": json.loads(row["approved_assets_json"]),
        "is_approved": bool(row["is_approved"]),
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
    }


def create_character(data: CharacterCreate) -> Dict[str, Any]:
    char_id = data.id or f"char_{uuid.uuid4().hex[:8]}"
    now = utc_now()
    with get_db() as conn:
        conn.execute(
            """
            INSERT INTO characters (
                id, name, version, physical_description, face_refs_json,
                front_ref, profile_ref, full_body_ref, clothing_configs_json,
                voice_profile_json, approved_assets_json, is_approved, created_at, updated_at
            ) VALUES (?, ?, 1, ?, ?, ?, ?, ?, ?, ?, ?, 0, ?, ?)
            """,
            (
                char_id,
                data.name,
                data.physical_description,
                json.dumps(data.face_refs),
                data.front_ref,
                data.profile_ref,
                data.full_body_ref,
                json.dumps(data.clothing_configs),
                json.dumps(data.voice_profile),
                json.dumps(data.approved_assets),
                now,
                now,
            ),
        )
        row = conn.execute("SELECT * FROM characters WHERE id = ?", (char_id,)).fetchone()
    return _row_to_character(row)


def list_characters() -> List[Dict[str, Any]]:
    with get_db() as conn:
        rows = conn.execute("SELECT * FROM characters ORDER BY created_at DESC").fetchall()
    return [_row_to_character(r) for r in rows]


def get_character(char_id: str) -> Optional[Dict[str, Any]]:
    with get_db() as conn:
        row = conn.execute("SELECT * FROM characters WHERE id = ?", (char_id,)).fetchone()
    return _row_to_character(row) if row else None


def approve_character(char_id: str, approved_assets: Optional[List[str]] = None) -> Dict[str, Any]:
    """Lock character references so they are reused and never unnecessarily regenerated."""
    with get_db() as conn:
        row = conn.execute("SELECT * FROM characters WHERE id = ?", (char_id,)).fetchone()
        if not row:
            raise ValueError(f"Character not found: {char_id}")
        assets = approved_assets if approved_assets is not None else json.loads(row["approved_assets_json"])
        if not assets:
            # Automatically collect non-empty reference paths/URLs
            assets = [
                p
                for p in [
                    *json.loads(row["face_refs_json"]),
                    row["front_ref"],
                    row["profile_ref"],
                    row["full_body_ref"],
                ]
                if p
            ]
        conn.execute(
            "UPDATE characters SET is_approved = 1, approved_assets_json = ?, updated_at = ? WHERE id = ?",
            (json.dumps(assets), utc_now(), char_id),
        )
        updated = conn.execute("SELECT * FROM characters WHERE id = ?", (char_id,)).fetchone()
    return _row_to_character(updated)


def create_environment(data: EnvironmentCreate) -> Dict[str, Any]:
    env_id = data.id or f"env_{uuid.uuid4().hex[:8]}"
    now = utc_now()
    with get_db() as conn:
        conn.execute(
            "INSERT INTO environments (id, name, description, image_path, is_approved, created_at) VALUES (?, ?, ?, ?, ?, ?)",
            (env_id, data.name, data.description, data.image_path, int(data.is_approved), now),
        )
        row = conn.execute("SELECT * FROM environments WHERE id = ?", (env_id,)).fetchone()
    return dict(row)


def list_environments() -> List[Dict[str, Any]]:
    with get_db() as conn:
        rows = conn.execute("SELECT * FROM environments ORDER BY created_at DESC").fetchall()
    return [dict(r) for r in rows]

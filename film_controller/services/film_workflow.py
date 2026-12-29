"""Film Production Workflow: Project Bible, Scenes, Shots, Manifests, and Async Queue."""

import asyncio
import json
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional

from config import DEFAULT_MAX_RETRIES, LIVE_API_ENABLED, MANIFESTS_DIR, SCENES_DIR
from database import get_db, utc_now
from providers import GenerationRequest, get_provider
from schemas import FilmCreate, SceneCreate, ShotCreate
from services.assembler import render_static_image_camera_motion
from services.budget_manager import (
    check_budget_before_generation,
    estimate_generation_cost,
    record_ledger_entry,
)
from services.character_service import get_character

# Async generation queue (in-process worker lock per shot)
_active_tasks: Dict[str, asyncio.Task] = {}


def _row_to_film(row) -> Dict[str, Any]:
    return {
        "id": row["id"],
        "title": row["title"],
        "project_bible": json.loads(row["project_bible_json"]),
        "screenplay": row["screenplay"],
        "budget_usd": row["budget_usd"],
        "spent_usd": row["spent_usd"],
        "aspect_ratio": row["aspect_ratio"],
        "status": row["status"],
        "final_render_path": row["final_render_path"],
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
    }


def _row_to_shot(row) -> Dict[str, Any]:
    return {
        "id": row["id"],
        "scene_id": row["scene_id"],
        "film_id": row["film_id"],
        "shot_number": row["shot_number"],
        "prompt": row["prompt"],
        "character_ids": json.loads(row["character_ids_json"]),
        "provider": row["provider"],
        "resolution": row["resolution"],
        "duration_sec": row["duration_sec"],
        "aspect_ratio": row["aspect_ratio"],
        "reference_images": json.loads(row["reference_images_json"]),
        "reference_video_url": row["reference_video_url"],
        "reference_audio_url": row["reference_audio_url"],
        "enable_audio": bool(row["enable_audio"]),
        "is_hero_shot": bool(row["is_hero_shot"]),
        "is_static_local": bool(row["is_static_local"]),
        "estimated_cost_usd": row["estimated_cost_usd"],
        "actual_cost_usd": row["actual_cost_usd"],
        "retry_count": row["retry_count"],
        "max_retries": row["max_retries"],
        "requires_approval": bool(row["requires_approval"]),
        "approved_by_user": bool(row["approved_by_user"]),
        "status": row["status"],
        "provider_job_id": row["provider_job_id"],
        "was_billed": bool(row["was_billed"]),
        "output_path": row["output_path"],
        "error_message": row["error_message"],
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
    }


def create_film(data: FilmCreate) -> Dict[str, Any]:
    film_id = data.id or f"film_{uuid.uuid4().hex[:8]}"
    now = utc_now()
    with get_db() as conn:
        conn.execute(
            """
            INSERT INTO films (id, title, project_bible_json, screenplay, budget_usd, aspect_ratio, status, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, 'planning', ?, ?)
            """,
            (
                film_id,
                data.title,
                json.dumps(data.project_bible),
                data.screenplay,
                data.budget_usd,
                data.aspect_ratio,
                now,
                now,
            ),
        )
        row = conn.execute("SELECT * FROM films WHERE id = ?", (film_id,)).fetchone()
    return _row_to_film(row)


def list_films() -> List[Dict[str, Any]]:
    with get_db() as conn:
        rows = conn.execute("SELECT * FROM films ORDER BY created_at DESC").fetchall()
    return [_row_to_film(r) for r in rows]


def get_film_detail(film_id: str) -> Dict[str, Any]:
    with get_db() as conn:
        film_row = conn.execute("SELECT * FROM films WHERE id = ?", (film_id,)).fetchone()
        if not film_row:
            raise ValueError(f"Film not found: {film_id}")
        scene_rows = conn.execute(
            "SELECT * FROM scenes WHERE film_id = ? ORDER BY scene_number ASC", (film_id,)
        ).fetchall()
        scenes = []
        for s in scene_rows:
            shot_rows = conn.execute(
                "SELECT * FROM shots WHERE scene_id = ? ORDER BY shot_number ASC", (s["id"],)
            ).fetchall()
            s_dict = dict(s)
            s_dict["is_approved"] = bool(s_dict["is_approved"])
            s_dict["shots"] = [_row_to_shot(sh) for sh in shot_rows]
            scenes.append(s_dict)
    film = _row_to_film(film_row)
    film["scenes"] = scenes
    return film


def create_scene(film_id: str, data: SceneCreate) -> Dict[str, Any]:
    scene_id = data.id or f"scene_{uuid.uuid4().hex[:8]}"
    now = utc_now()
    manifest_file = MANIFESTS_DIR / f"{film_id}_{scene_id}.json"
    with get_db() as conn:
        if not conn.execute("SELECT id FROM films WHERE id = ?", (film_id,)).fetchone():
            raise ValueError(f"Film not found: {film_id}")
        conn.execute(
            """
            INSERT INTO scenes (
                id, film_id, scene_number, title, description, environment_id,
                storyboard_image, budget_usd, status, manifest_path, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'planned', ?, ?, ?)
            """,
            (
                scene_id,
                film_id,
                data.scene_number,
                data.title,
                data.description,
                data.environment_id,
                data.storyboard_image,
                data.budget_usd,
                str(manifest_file),
                now,
                now,
            ),
        )
        row = conn.execute("SELECT * FROM scenes WHERE id = ?", (scene_id,)).fetchone()
    write_scene_manifest(scene_id)
    return dict(row)


def write_scene_manifest(scene_id: str) -> str:
    """Persist a JSON scene manifest referencing the Project Bible, characters, and shots."""
    with get_db() as conn:
        scene = conn.execute("SELECT * FROM scenes WHERE id = ?", (scene_id,)).fetchone()
        if not scene:
            raise ValueError(f"Scene not found: {scene_id}")
        film = conn.execute("SELECT * FROM films WHERE id = ?", (scene["film_id"],)).fetchone()
        shots = conn.execute(
            "SELECT * FROM shots WHERE scene_id = ? ORDER BY shot_number ASC", (scene_id,)
        ).fetchall()

    manifest = {
        "film_id": film["id"],
        "film_title": film["title"],
        "project_bible": json.loads(film["project_bible_json"]),
        "scene_id": scene["id"],
        "scene_number": scene["scene_number"],
        "scene_title": scene["title"],
        "description": scene["description"],
        "environment_id": scene["environment_id"],
        "budget_usd": scene["budget_usd"],
        "spent_usd": scene["spent_usd"],
        "is_approved": bool(scene["is_approved"]),
        "shots": [_row_to_shot(sh) for sh in shots],
        "updated_at": utc_now(),
    }
    mpath = Path(scene["manifest_path"]) if scene["manifest_path"] else (MANIFESTS_DIR / f"{film['id']}_{scene_id}.json")
    mpath.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return str(mpath)


def add_shot(scene_id: str, data: ShotCreate) -> Dict[str, Any]:
    with get_db() as conn:
        scene = conn.execute("SELECT * FROM scenes WHERE id = ?", (scene_id,)).fetchone()
        if not scene:
            raise ValueError(f"Scene not found: {scene_id}")
        film_id = scene["film_id"]

    # Auto-collect approved character reference assets (never regenerate approved refs)
    ref_images = list(data.reference_images)
    for cid in data.character_ids:
        ch = get_character(cid)
        if ch:
            for asset in ch["approved_assets"] or ch["face_refs"]:
                if asset and asset not in ref_images:
                    ref_images.append(asset)

    provider_name = "local_static_ffmpeg" if data.is_static_local else data.provider
    if data.is_hero_shot and not data.is_static_local:
        provider_name = "kling_4_omni"

    est = estimate_generation_cost(
        provider=provider_name,
        resolution=data.resolution,
        duration_sec=data.duration_sec,
        reference_image_count=len(ref_images),
        has_reference_video=bool(data.reference_video_url),
        enable_audio=data.enable_audio,
    )

    shot_id = data.id or f"shot_{uuid.uuid4().hex[:8]}"
    now = utc_now()
    with get_db() as conn:
        conn.execute(
            """
            INSERT INTO shots (
                id, scene_id, film_id, shot_number, prompt, character_ids_json,
                provider, resolution, duration_sec, aspect_ratio, reference_images_json,
                reference_video_url, reference_audio_url, enable_audio, is_hero_shot,
                is_static_local, estimated_cost_usd, max_retries, requires_approval,
                approved_by_user, status, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'planned', ?, ?)
            """,
            (
                shot_id,
                scene_id,
                film_id,
                data.shot_number,
                data.prompt,
                json.dumps(data.character_ids),
                provider_name,
                data.resolution,
                data.duration_sec,
                data.aspect_ratio,
                json.dumps(ref_images),
                data.reference_video_url,
                data.reference_audio_url,
                int(data.enable_audio),
                int(data.is_hero_shot),
                int(data.is_static_local),
                est["estimated_cost_usd"],
                DEFAULT_MAX_RETRIES,
                int(est["requires_manual_approval"]),
                int(not est["requires_manual_approval"]),
                now,
                now,
            ),
        )
        row = conn.execute("SELECT * FROM shots WHERE id = ?", (shot_id,)).fetchone()
    write_scene_manifest(scene_id)
    return _row_to_shot(row)


def approve_shot(shot_id: str) -> Dict[str, Any]:
    with get_db() as conn:
        if not conn.execute("SELECT id FROM shots WHERE id = ?", (shot_id,)).fetchone():
            raise ValueError(f"Shot not found: {shot_id}")
        conn.execute("UPDATE shots SET approved_by_user = 1, updated_at = ? WHERE id = ?", (utc_now(), shot_id))
        row = conn.execute("SELECT * FROM shots WHERE id = ?", (shot_id,)).fetchone()
    write_scene_manifest(row["scene_id"])
    return _row_to_shot(row)


def approve_scene(scene_id: str) -> Dict[str, Any]:
    with get_db() as conn:
        if not conn.execute("SELECT id FROM scenes WHERE id = ?", (scene_id,)).fetchone():
            raise ValueError(f"Scene not found: {scene_id}")
        conn.execute("UPDATE scenes SET is_approved = 1, status = 'approved', updated_at = ? WHERE id = ?", (utc_now(), scene_id))
        row = conn.execute("SELECT * FROM scenes WHERE id = ?", (scene_id,)).fetchone()
    write_scene_manifest(scene_id)
    return dict(row)


async def execute_shot_generation(shot_id: str) -> Dict[str, Any]:
    """Execute a single shot with strict budget, approval, and retry-billing safeguards."""
    with get_db() as conn:
        row = conn.execute("SELECT * FROM shots WHERE id = ?", (shot_id,)).fetchone()
        if not row:
            raise ValueError(f"Shot not found: {shot_id}")
        shot = _row_to_shot(row)

    # 1. Manual approval gate for expensive shots / 1080p
    if shot["requires_approval"] and not shot["approved_by_user"]:
        raise PermissionError(
            f"Shot {shot_id} (${shot['estimated_cost_usd']:.2f}) requires manual approval before generation."
        )

    # 2. Retry & billing check (guide.md Section 4)
    if shot["status"] == "failed":
        if shot["retry_count"] >= shot["max_retries"]:
            raise RuntimeError(f"Shot {shot_id} reached max retry count ({shot['max_retries']}).")
        if shot["provider_job_id"] and not shot["is_static_local"]:
            adapter = get_provider(shot["provider"])
            was_billed = await adapter.check_billing_status(shot["provider_job_id"])
            if was_billed:
                raise RuntimeError(
                    f"Retry blocked for {shot_id}: previous job {shot['provider_job_id']} may have been billed."
                )

    # 3. Hard budget enforcement ($50/month + per-film + per-scene)
    allowed, reason = check_budget_before_generation(shot["film_id"], shot["scene_id"], shot["estimated_cost_usd"])
    if not allowed:
        raise PermissionError(reason)

    scene_out_dir = SCENES_DIR / shot["film_id"] / shot["scene_id"]
    scene_out_dir.mkdir(parents=True, exist_ok=True)

    with get_db() as conn:
        conn.execute("UPDATE shots SET status = 'generating', error_message = '', updated_at = ? WHERE id = ?", (utc_now(), shot_id))

    # 4. Local free static image camera animation path
    if shot["is_static_local"] or shot["provider"] == "local_static_ffmpeg":
        out_path = scene_out_dir / f"{shot_id}_static.mp4"
        img_src = shot["reference_images"][0] if shot["reference_images"] else ""
        render_static_image_camera_motion(
            image_path=img_src,
            output_path=str(out_path),
            duration_sec=shot["duration_sec"],
            aspect_ratio=shot["aspect_ratio"],
        )
        with get_db() as conn:
            conn.execute(
                "UPDATE shots SET status = 'completed', output_path = ?, actual_cost_usd = 0.0, updated_at = ? WHERE id = ?",
                (str(out_path), utc_now(), shot_id),
            )
            updated = conn.execute("SELECT * FROM shots WHERE id = ?", (shot_id,)).fetchone()
        record_ledger_entry(
            film_id=shot["film_id"],
            scene_id=shot["scene_id"],
            shot_id=shot_id,
            provider="local_static_ffmpeg",
            operation="static_camera_motion",
            estimated_usd=0.0,
            actual_usd=0.0,
            was_billed=False,
            is_mock=False,
            status="completed",
            notes="Free local FFmpeg render",
        )
        write_scene_manifest(shot["scene_id"])
        return _row_to_shot(updated)

    # 5. Provider API generation (Mock Mode unless LIVE_API_ENABLED=true)
    adapter = get_provider(shot["provider"])
    req = GenerationRequest(
        shot_id=shot_id,
        prompt=shot["prompt"],
        resolution=shot["resolution"],
        duration_sec=shot["duration_sec"],
        aspect_ratio=shot["aspect_ratio"],
        reference_images=shot["reference_images"],
        reference_video_url=shot["reference_video_url"],
        reference_audio_url=shot["reference_audio_url"],
        enable_audio=shot["enable_audio"],
        output_dir=scene_out_dir,
    )
    result = await adapter.submit_and_wait(req, estimated_cost=shot["estimated_cost_usd"])

    new_status = "completed" if result.success else "failed"
    retry_inc = 0 if result.success else 1
    with get_db() as conn:
        conn.execute(
            """
            UPDATE shots
            SET status = ?, provider_job_id = ?, was_billed = ?, actual_cost_usd = ?,
                output_path = ?, error_message = ?, retry_count = retry_count + ?, updated_at = ?
            WHERE id = ?
            """,
            (
                new_status,
                result.provider_job_id,
                int(result.was_billed),
                result.actual_cost_usd,
                result.output_path,
                result.error_message,
                retry_inc,
                utc_now(),
                shot_id,
            ),
        )
        updated = conn.execute("SELECT * FROM shots WHERE id = ?", (shot_id,)).fetchone()

    record_ledger_entry(
        film_id=shot["film_id"],
        scene_id=shot["scene_id"],
        shot_id=shot_id,
        provider=shot["provider"],
        operation="video_generation",
        estimated_usd=shot["estimated_cost_usd"],
        actual_usd=result.actual_cost_usd,
        was_billed=result.was_billed,
        is_mock=result.is_mock,
        status=new_status,
        notes=f"job={result.provider_job_id}; live={LIVE_API_ENABLED}" + (f"; err={result.error_message}" if result.error_message else ""),
    )
    write_scene_manifest(shot["scene_id"])
    return _row_to_shot(updated)


def enqueue_shot_generation(shot_id: str) -> str:
    """Queue shot generation asynchronously without blocking FastAPI."""
    if shot_id in _active_tasks and not _active_tasks[shot_id].done():
        return "already_queued"
    task = asyncio.create_task(execute_shot_generation(shot_id))
    _active_tasks[shot_id] = task
    return "queued"


def list_generation_history(limit: int = 50) -> List[Dict[str, Any]]:
    with get_db() as conn:
        rows = conn.execute(
            "SELECT * FROM spending_ledger ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
    return [dict(r) for r in rows]

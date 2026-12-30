"""FastAPI backend for Lilo Studio Manager."""

from concurrent.futures import ThreadPoolExecutor
import json
import pathlib
import re
import shutil
import uuid
from typing import Any

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from config import (
    DEFAULT_PROJECT_SLUG,
    FRONTEND_DIR,
    STUDIO_ROOT,
    ensure_episode_dirs,
    ensure_scene_dirs,
    episode_dir,
    from_rel_path,
    to_rel_path,
    universe_dir,
)
from database import db_session, init_db, row_to_dict, utcnow
from media_service import assemble_clips_balanced, extract_last_frame, measure_lufs, probe_video

init_db()

app = FastAPI(title="Lilo Studio Manager", version="1.0.0")
app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")

EXECUTOR = ThreadPoolExecutor(max_workers=2)
JOBS: dict[str, dict[str, Any]] = {}


def _safe_filename(name: str) -> str:
    return re.sub(r"[^a-zA-Z0-9._-]+", "_", name).strip("_") or "file"


# ---------------------------------------------------------------------------
# UI & Media Serving
# ---------------------------------------------------------------------------

@app.get("/")
def serve_ui():
    return FileResponse(str(FRONTEND_DIR / "index.html"))


@app.get("/media/{rel_path:path}")
def serve_media(rel_path: str):
    target = (STUDIO_ROOT / rel_path).resolve()
    if not str(target).startswith(str(STUDIO_ROOT.resolve())) or not target.is_file():
        raise HTTPException(status_code=404, detail="Media file not found")
    return FileResponse(str(target))


@app.get("/api/health")
def health():
    return {"status": "ok", "studio_root": str(STUDIO_ROOT)}


# ---------------------------------------------------------------------------
# Overview & Bible
# ---------------------------------------------------------------------------

@app.get("/api/overview")
def get_overview():
    with db_session() as conn:
        projects = [row_to_dict(r) for r in conn.execute("SELECT * FROM projects ORDER BY created_at").fetchall()]
        episodes = [row_to_dict(r) for r in conn.execute("SELECT * FROM episodes ORDER BY episode_number").fetchall()]
        for ep in episodes:
            counts = conn.execute(
                "SELECT status, COUNT(*) as c FROM scenes WHERE episode_id = ? GROUP BY status",
                (ep["id"],),
            ).fetchall()
            ep["status_counts"] = {r["status"]: r["c"] for r in counts}
            ep["total_scenes"] = sum(r["c"] for r in counts)
            ep["approved_scenes"] = ep["status_counts"].get("approved", 0)
        char_count = conn.execute("SELECT COUNT(*) FROM characters").fetchone()[0]
        env_count = conn.execute("SELECT COUNT(*) FROM environments").fetchone()[0]
        obj_count = conn.execute("SELECT COUNT(*) FROM objects").fetchone()[0]
        asset_count = conn.execute("SELECT COUNT(*) FROM assets").fetchone()[0]
    return {
        "projects": projects,
        "episodes": episodes,
        "counts": {
            "characters": char_count,
            "environments": env_count,
            "objects": obj_count,
            "assets": asset_count,
        },
        "active_jobs": [j for j in JOBS.values() if j["status"] == "running"],
    }


@app.get("/api/bible")
def get_bible():
    with db_session() as conn:
        templates = [row_to_dict(r) for r in conn.execute("SELECT * FROM prompt_templates ORDER BY version DESC").fetchall()]
        characters = [row_to_dict(r) for r in conn.execute("SELECT * FROM characters ORDER BY id").fetchall()]
        environments = [row_to_dict(r) for r in conn.execute("SELECT * FROM environments ORDER BY id").fetchall()]
        objects = [row_to_dict(r) for r in conn.execute("SELECT * FROM objects ORDER BY id").fetchall()]
        assets = [row_to_dict(r) for r in conn.execute("SELECT * FROM assets ORDER BY created_at DESC").fetchall()]
    return {
        "prompt_templates": templates,
        "characters": characters,
        "environments": environments,
        "objects": objects,
        "assets": assets,
    }


class CharacterCreate(BaseModel):
    id: str
    name: str
    role: str = ""
    canonical_appearance: str = ""
    identity_rules: str = ""
    story_state_rules: str = ""


@app.post("/api/bible/characters")
def create_character(req: CharacterCreate):
    now = utcnow()
    with db_session() as conn:
        proj = conn.execute("SELECT id FROM projects LIMIT 1").fetchone()
        if not proj:
            raise HTTPException(status_code=400, detail="No project found")
        conn.execute(
            """INSERT OR REPLACE INTO characters
               (id, project_id, name, role, canonical_appearance, identity_rules, story_state_rules, version, status, created_at, updated_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, 1, 'approved', ?, ?)""",
            (req.id.upper(), proj["id"], req.name, req.role, req.canonical_appearance, req.identity_rules, req.story_state_rules, now, now),
        )
    (universe_dir() / "characters" / _safe_filename(req.name.lower())).mkdir(parents=True, exist_ok=True)
    return {"status": "ok", "id": req.id.upper()}


class EnvironmentCreate(BaseModel):
    id: str
    name: str
    description: str = ""
    lighting_palette: str = ""


@app.post("/api/bible/environments")
def create_environment(req: EnvironmentCreate):
    now = utcnow()
    with db_session() as conn:
        proj = conn.execute("SELECT id FROM projects LIMIT 1").fetchone()
        if not proj:
            raise HTTPException(status_code=400, detail="No project found")
        conn.execute(
            """INSERT OR REPLACE INTO environments
               (id, project_id, name, description, lighting_palette, version, status, created_at, updated_at)
               VALUES (?, ?, ?, ?, ?, 1, 'approved', ?, ?)""",
            (req.id.upper(), proj["id"], req.name, req.description, req.lighting_palette, now, now),
        )
    return {"status": "ok", "id": req.id.upper()}


class ObjectCreate(BaseModel):
    id: str
    name: str
    story_use: str = ""
    state_rules: str = ""


@app.post("/api/bible/objects")
def create_object(req: ObjectCreate):
    now = utcnow()
    with db_session() as conn:
        proj = conn.execute("SELECT id FROM projects LIMIT 1").fetchone()
        if not proj:
            raise HTTPException(status_code=400, detail="No project found")
        conn.execute(
            """INSERT OR REPLACE INTO objects
               (id, project_id, name, story_use, state_rules, version, status, created_at, updated_at)
               VALUES (?, ?, ?, ?, ?, 1, 'approved', ?, ?)""",
            (req.id.upper(), proj["id"], req.name, req.story_use, req.state_rules, now, now),
        )
    return {"status": "ok", "id": req.id.upper()}


@app.post("/api/bible/assets")
async def upload_bible_asset(
    entity_type: str = Form(...),
    entity_id: str = Form(...),
    label: str = Form(...),
    notes: str = Form(""),
    file: UploadFile = File(...),
):
    folder_map = {
        "character": universe_dir() / "characters" / _safe_filename(entity_id.lower()),
        "environment": universe_dir() / "environments",
        "object": universe_dir() / "objects",
        "world_style": universe_dir() / "world-style-bible",
    }
    dest_dir = folder_map.get(entity_type, universe_dir() / "world-style-bible")
    dest_dir.mkdir(parents=True, exist_ok=True)
    asset_id = f"AST_{uuid.uuid4().hex[:8].upper()}"
    fname = f"{asset_id}_{_safe_filename(file.filename or 'ref.png')}"
    dest_path = dest_dir / fname
    with dest_path.open("wb") as f:
        shutil.copyfileobj(file.file, f)

    now = utcnow()
    with db_session() as conn:
        proj = conn.execute("SELECT id FROM projects LIMIT 1").fetchone()
        conn.execute(
            """INSERT INTO assets (id, project_id, entity_type, entity_id, label, file_path, mime_type, version, is_approved, notes, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, 1, 1, ?, ?)""",
            (asset_id, proj["id"], entity_type, entity_id, label, to_rel_path(dest_path), file.content_type or "image/jpeg", notes, now),
        )
    return {"status": "ok", "asset_id": asset_id, "file_path": to_rel_path(dest_path)}


# ---------------------------------------------------------------------------
# Episodes & Scenes
# ---------------------------------------------------------------------------

class EpisodeCreate(BaseModel):
    episode_number: int
    title: str
    premise: str = ""
    planned_scene_count: int = 45
    target_clip_seconds: float = 8.0


@app.post("/api/episodes")
def create_episode(req: EpisodeCreate):
    ep_id = f"EP{req.episode_number:03d}"
    now = utcnow()
    with db_session() as conn:
        proj = conn.execute("SELECT id FROM projects LIMIT 1").fetchone()
        if not proj:
            raise HTTPException(status_code=400, detail="No project found")
        if conn.execute("SELECT 1 FROM episodes WHERE id = ?", (ep_id,)).fetchone():
            raise HTTPException(status_code=409, detail=f"Episode {ep_id} already exists")
        conn.execute(
            """INSERT INTO episodes (id, project_id, episode_number, title, premise, aspect_ratio, target_clip_seconds, planned_scene_count, status, created_at, updated_at)
               VALUES (?, ?, ?, ?, ?, '16:9', ?, ?, 'planned', ?, ?)""",
            (ep_id, proj["id"], req.episode_number, req.title, req.premise, req.target_clip_seconds, req.planned_scene_count, now, now),
        )
    ep_path = ensure_episode_dirs(ep_id, DEFAULT_PROJECT_SLUG)
    (ep_path / "episode.json").write_text(
        json.dumps({"id": ep_id, "title": req.title, "premise": req.premise, "created_at": now}, indent=2),
        encoding="utf-8",
    )
    return {"status": "ok", "episode_id": ep_id}


@app.get("/api/episodes/{episode_id}")
def get_episode(episode_id: str):
    with db_session() as conn:
        ep = row_to_dict(conn.execute("SELECT * FROM episodes WHERE id = ?", (episode_id,)).fetchone())
        if not ep:
            raise HTTPException(status_code=404, detail="Episode not found")
        acts = [row_to_dict(r) for r in conn.execute("SELECT * FROM acts WHERE episode_id = ? ORDER BY act_number", (episode_id,)).fetchall()]
        scenes = [row_to_dict(r) for r in conn.execute("SELECT * FROM scenes WHERE episode_id = ? ORDER BY scene_number", (episode_id,)).fetchall()]
        gen_counts = {
            r["scene_id"]: r["c"]
            for r in conn.execute(
                "SELECT scene_id, COUNT(*) as c FROM generations WHERE scene_id IN (SELECT id FROM scenes WHERE episode_id = ?) GROUP BY scene_id",
                (episode_id,),
            ).fetchall()
        }
        for s in scenes:
            s["take_count"] = gen_counts.get(s["id"], 0)
        exports = [row_to_dict(r) for r in conn.execute("SELECT * FROM exports WHERE episode_id = ? ORDER BY created_at DESC", (episode_id,)).fetchall()]
        shorts = [row_to_dict(r) for r in conn.execute("SELECT * FROM shorts WHERE episode_id = ? ORDER BY created_at DESC", (episode_id,)).fetchall()]
    return {"episode": ep, "acts": acts, "scenes": scenes, "exports": exports, "shorts": shorts}


class SceneCreate(BaseModel):
    scene_number: int
    act_number: int = 1
    title: str
    source_description: str = ""
    video_prompt: str = ""
    camera_direction: str = ""
    audio_direction: str = ""
    ending_frame_note: str = ""
    dialogue_albanian: str = ""
    dialogue_english: str = ""
    characters: list[str] = ["CHAR_LILO"]
    environment_id: str = ""
    objects: list[str] = []


@app.post("/api/episodes/{episode_id}/scenes")
def create_scene(episode_id: str, req: SceneCreate):
    scene_id = f"{episode_id}_SC{req.scene_number:03d}"
    now = utcnow()
    with db_session() as conn:
        if not conn.execute("SELECT 1 FROM episodes WHERE id = ?", (episode_id,)).fetchone():
            raise HTTPException(status_code=404, detail="Episode not found")
        conn.execute(
            """INSERT INTO scenes (
                   id, episode_id, act_number, scene_number, title, source_description,
                   video_prompt, camera_direction, audio_direction, ending_frame_note,
                   dialogue_albanian, dialogue_english, characters_json, environment_id, objects_json,
                   flow_prompt_version, status, created_at, updated_at
               ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, 'planned', ?, ?)""",
            (
                scene_id, episode_id, req.act_number, req.scene_number, req.title, req.source_description,
                req.video_prompt, req.camera_direction, req.audio_direction, req.ending_frame_note,
                req.dialogue_albanian, req.dialogue_english, json.dumps(req.characters), req.environment_id,
                json.dumps(req.objects), now, now,
            ),
        )
        conn.execute(
            """INSERT INTO scene_prompt_versions (scene_id, version, video_prompt, camera_direction, audio_direction, ending_frame_note, dialogue_albanian, notes, created_at)
               VALUES (?, 1, ?, ?, ?, ?, ?, 'Initial prompt', ?)""",
            (scene_id, req.video_prompt, req.camera_direction, req.audio_direction, req.ending_frame_note, req.dialogue_albanian, now),
        )
    ensure_scene_dirs(episode_id, req.scene_number, DEFAULT_PROJECT_SLUG)
    return {"status": "ok", "scene_id": scene_id}


@app.get("/api/scenes/{scene_id}")
def get_scene_detail(scene_id: str):
    with db_session() as conn:
        scene = row_to_dict(conn.execute("SELECT * FROM scenes WHERE id = ?", (scene_id,)).fetchone())
        if not scene:
            raise HTTPException(status_code=404, detail="Scene not found")
        generations = [
            row_to_dict(r)
            for r in conn.execute("SELECT * FROM generations WHERE scene_id = ? ORDER BY take_number DESC", (scene_id,)).fetchall()
        ]
        prompt_versions = [
            row_to_dict(r)
            for r in conn.execute("SELECT * FROM scene_prompt_versions WHERE scene_id = ? ORDER BY version DESC", (scene_id,)).fetchall()
        ]
        reviews = [
            row_to_dict(r)
            for r in conn.execute("SELECT * FROM reviews WHERE scene_id = ? ORDER BY created_at DESC", (scene_id,)).fetchall()
        ]
        prev_scene = row_to_dict(
            conn.execute(
                "SELECT id, scene_number, title, ending_frame_note, continuity_out, continuity_frame_path FROM scenes WHERE episode_id = ? AND scene_number = ?",
                (scene["episode_id"], scene["scene_number"] - 1),
            ).fetchone()
        )
    return {
        "scene": scene,
        "generations": generations,
        "prompt_versions": prompt_versions,
        "reviews": reviews,
        "previous_scene": prev_scene,
    }


class SceneUpdate(BaseModel):
    title: str | None = None
    video_prompt: str | None = None
    camera_direction: str | None = None
    audio_direction: str | None = None
    ending_frame_note: str | None = None
    dialogue_albanian: str | None = None
    dialogue_english: str | None = None
    continuity_in: str | None = None
    continuity_out: str | None = None
    status: str | None = None
    version_notes: str = "Updated prompt"


@app.patch("/api/scenes/{scene_id}")
def update_scene(scene_id: str, req: SceneUpdate):
    now = utcnow()
    with db_session() as conn:
        scene = row_to_dict(conn.execute("SELECT * FROM scenes WHERE id = ?", (scene_id,)).fetchone())
        if not scene:
            raise HTTPException(status_code=404, detail="Scene not found")

        prompt_changed = any(
            getattr(req, f) is not None and getattr(req, f) != scene[f]
            for f in ("video_prompt", "camera_direction", "audio_direction", "ending_frame_note", "dialogue_albanian")
        )
        new_ver = scene["flow_prompt_version"] + 1 if prompt_changed else scene["flow_prompt_version"]

        fields = {
            "title": req.title if req.title is not None else scene["title"],
            "video_prompt": req.video_prompt if req.video_prompt is not None else scene["video_prompt"],
            "camera_direction": req.camera_direction if req.camera_direction is not None else scene["camera_direction"],
            "audio_direction": req.audio_direction if req.audio_direction is not None else scene["audio_direction"],
            "ending_frame_note": req.ending_frame_note if req.ending_frame_note is not None else scene["ending_frame_note"],
            "dialogue_albanian": req.dialogue_albanian if req.dialogue_albanian is not None else scene["dialogue_albanian"],
            "dialogue_english": req.dialogue_english if req.dialogue_english is not None else scene["dialogue_english"],
            "continuity_in": req.continuity_in if req.continuity_in is not None else scene["continuity_in"],
            "continuity_out": req.continuity_out if req.continuity_out is not None else scene["continuity_out"],
            "status": req.status if req.status is not None else scene["status"],
        }
        conn.execute(
            """UPDATE scenes SET
                   title=?, video_prompt=?, camera_direction=?, audio_direction=?,
                   ending_frame_note=?, dialogue_albanian=?, dialogue_english=?,
                   continuity_in=?, continuity_out=?, status=?,
                   flow_prompt_version=?, updated_at=?
               WHERE id=?""",
            (
                fields["title"], fields["video_prompt"], fields["camera_direction"], fields["audio_direction"],
                fields["ending_frame_note"], fields["dialogue_albanian"], fields["dialogue_english"],
                fields["continuity_in"], fields["continuity_out"], fields["status"],
                new_ver, now, scene_id,
            ),
        )
        if prompt_changed:
            conn.execute(
                """INSERT INTO scene_prompt_versions (scene_id, version, video_prompt, camera_direction, audio_direction, ending_frame_note, dialogue_albanian, notes, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    scene_id, new_ver, fields["video_prompt"], fields["camera_direction"],
                    fields["audio_direction"], fields["ending_frame_note"], fields["dialogue_albanian"],
                    req.version_notes, now,
                ),
            )
    return {"status": "ok", "flow_prompt_version": new_ver}


# ---------------------------------------------------------------------------
# Google Flow Scene Pack Builder
# ---------------------------------------------------------------------------

@app.get("/api/scenes/{scene_id}/flow-pack")
def build_flow_pack(scene_id: str):
    with db_session() as conn:
        scene = row_to_dict(conn.execute("SELECT * FROM scenes WHERE id = ?", (scene_id,)).fetchone())
        if not scene:
            raise HTTPException(status_code=404, detail="Scene not found")
        tmpl = row_to_dict(conn.execute("SELECT * FROM prompt_templates WHERE is_active = 1 ORDER BY version DESC LIMIT 1").fetchone())
        char_ids = scene.get("characters", [])
        chars = []
        if char_ids:
            q = ",".join("?" for _ in char_ids)
            chars = [row_to_dict(r) for r in conn.execute(f"SELECT * FROM characters WHERE id IN ({q})", char_ids).fetchall()]
        env = row_to_dict(conn.execute("SELECT * FROM environments WHERE id = ?", (scene["environment_id"],)).fetchone()) if scene["environment_id"] else None
        obj_ids = scene.get("objects", [])
        objs = []
        if obj_ids:
            q = ",".join("?" for _ in obj_ids)
            objs = [row_to_dict(r) for r in conn.execute(f"SELECT * FROM objects WHERE id IN ({q})", obj_ids).fetchall()]
        prev_scene = row_to_dict(
            conn.execute(
                "SELECT id, scene_number, title, ending_frame_note, continuity_out, continuity_frame_path FROM scenes WHERE episode_id = ? AND scene_number = ?",
                (scene["episode_id"], scene["scene_number"] - 1),
            ).fetchone()
        )
        # Collect matching reference images
        ref_entity_ids = list(char_ids) + ([scene["environment_id"]] if scene["environment_id"] else []) + list(obj_ids)
        assets = [row_to_dict(r) for r in conn.execute("SELECT * FROM assets WHERE entity_type = 'world_style' AND is_approved = 1").fetchall()]
        if ref_entity_ids:
            q = ",".join("?" for _ in ref_entity_ids)
            assets.extend(
                row_to_dict(r)
                for r in conn.execute(f"SELECT * FROM assets WHERE entity_id IN ({q}) AND is_approved = 1", ref_entity_ids).fetchall()
            )

    parts = []
    if tmpl:
        parts.append(tmpl["content"].strip())
    if chars:
        locks = "\n".join(f"- {c['name']} ({c['id']}): {c['canonical_appearance']}" for c in chars)
        parts.append(f"CHARACTER IDENTITY LOCKS:\n{locks}")
    if env:
        parts.append(f"ENVIRONMENT ({env['id']} – {env['name']}): {env['description']}")
    if prev_scene and (prev_scene.get("ending_frame_note") or prev_scene.get("continuity_out")):
        parts.append(
            f"CONTINUITY FROM PREVIOUS SCENE (SC{prev_scene['scene_number']:03d} – {prev_scene['title']}):\n"
            f"{prev_scene.get('continuity_out') or prev_scene.get('ending_frame_note')}"
        )
    parts.append(f"SCENE {scene['scene_number']:02d} – {scene['title'].upper()}:\n{scene['video_prompt']}")
    if scene.get("dialogue_english"):
        parts.append(f"DIALOGUE (ENGLISH): {scene['dialogue_english']}")
    elif scene.get("dialogue_albanian"):
        parts.append(f"DIALOGUE (ALBANIAN): {scene['dialogue_albanian']}")
    if scene.get("camera_direction"):
        parts.append(f"CAMERA: {scene['camera_direction']}")
    if scene.get("audio_direction"):
        parts.append(f"AUDIO: {scene['audio_direction']}")
    if scene.get("ending_frame_note"):
        parts.append(f"ENDING FRAME: {scene['ending_frame_note']}")

    assembled_prompt = "\n\n".join(p for p in parts if p)

    # Save latest pack markdown into SCxxx/prompt/
    sc_dir = ensure_scene_dirs(scene["episode_id"], scene["scene_number"])
    pack_file = sc_dir / "prompt" / f"flow_pack_v{scene['flow_prompt_version']}.txt"
    pack_file.write_text(assembled_prompt, encoding="utf-8")

    return {
        "scene_id": scene_id,
        "prompt_version": scene["flow_prompt_version"],
        "assembled_prompt": assembled_prompt,
        "previous_continuity_frame": prev_scene.get("continuity_frame_path") if prev_scene else "",
        "reference_assets": assets,
        "characters": chars,
        "environment": env,
        "objects": objs,
        "saved_pack_path": to_rel_path(pack_file),
    }


# ---------------------------------------------------------------------------
# Generations (Takes) & Review Approval
# ---------------------------------------------------------------------------

@app.post("/api/scenes/{scene_id}/generations")
async def upload_generation(
    scene_id: str,
    notes: str = Form(""),
    auto_approve: bool = Form(False),
    file: UploadFile = File(...),
):
    with db_session() as conn:
        scene = row_to_dict(conn.execute("SELECT * FROM scenes WHERE id = ?", (scene_id,)).fetchone())
        if not scene:
            raise HTTPException(status_code=404, detail="Scene not found")
        max_take = conn.execute("SELECT COALESCE(MAX(take_number), 0) FROM generations WHERE scene_id = ?", (scene_id,)).fetchone()[0]
        take_num = max_take + 1

    sc_dir = ensure_scene_dirs(scene["episode_id"], scene["scene_number"])
    gen_id = f"{scene_id}_T{take_num:02d}_{uuid.uuid4().hex[:6].upper()}"
    orig_name = file.filename or f"take_{take_num:02d}.mp4"
    dest_path = sc_dir / "generations" / f"take_{take_num:02d}_{_safe_filename(orig_name)}"
    with dest_path.open("wb") as f:
        shutil.copyfileobj(file.file, f)

    meta = probe_video(dest_path)
    lufs = round(measure_lufs(dest_path), 1)
    now = utcnow()

    with db_session() as conn:
        conn.execute(
            """INSERT INTO generations (id, scene_id, take_number, file_path, original_filename, prompt_version, duration_seconds, width, height, fps, lufs, status, notes, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'generated', ?, ?)""",
            (
                gen_id, scene_id, take_num, to_rel_path(dest_path), orig_name,
                scene["flow_prompt_version"], meta["duration_seconds"], meta["width"],
                meta["height"], meta["fps"], lufs, notes, now,
            ),
        )
        if scene["status"] in ("planned", "ready_for_flow", "regenerate", "rejected"):
            conn.execute("UPDATE scenes SET status='in_review', updated_at=? WHERE id=?", (now, scene_id))

    if auto_approve:
        return approve_generation(scene_id, gen_id, ReviewDecision(notes=notes or "Auto-approved on upload"))

    return {"status": "ok", "generation_id": gen_id, "take_number": take_num, "lufs": lufs, "file_path": to_rel_path(dest_path)}


class ReviewDecision(BaseModel):
    notes: str = ""
    checklist: dict[str, bool] = {}


@app.post("/api/scenes/{scene_id}/generations/{gen_id}/approve")
def approve_generation(scene_id: str, gen_id: str, req: ReviewDecision):
    now = utcnow()
    with db_session() as conn:
        scene = row_to_dict(conn.execute("SELECT * FROM scenes WHERE id = ?", (scene_id,)).fetchone())
        gen = row_to_dict(conn.execute("SELECT * FROM generations WHERE id = ? AND scene_id = ?", (gen_id, scene_id)).fetchone())
        if not scene or not gen:
            raise HTTPException(status_code=404, detail="Scene or generation not found")

        src_file = from_rel_path(gen["file_path"])
        sc_dir = ensure_scene_dirs(scene["episode_id"], scene["scene_number"])
        approved_copy = sc_dir / "approved" / f"{scene_id}_APPROVED.mp4"
        shutil.copy2(src_file, approved_copy)

        last_frame = sc_dir / "continuity" / "last_frame.jpg"
        extract_last_frame(approved_copy, last_frame)

        # Demote previous approved take to archived (never delete!)
        conn.execute("UPDATE generations SET status='archived' WHERE scene_id=? AND status='approved'", (scene_id,))
        conn.execute("UPDATE generations SET status='approved' WHERE id=?", (gen_id,))
        conn.execute(
            """UPDATE scenes SET status='approved', selected_generation_id=?, approved_generation_id=?,
                   continuity_frame_path=?, updated_at=? WHERE id=?""",
            (gen_id, gen_id, to_rel_path(last_frame), now, scene_id),
        )
        conn.execute(
            "INSERT INTO reviews (scene_id, generation_id, decision, checklist_json, notes, created_at) VALUES (?, ?, 'approved', ?, ?, ?)",
            (scene_id, gen_id, json.dumps(req.checklist), req.notes, now),
        )
    return {
        "status": "approved",
        "approved_file": to_rel_path(approved_copy),
        "continuity_frame": to_rel_path(last_frame),
    }


@app.post("/api/scenes/{scene_id}/generations/{gen_id}/reject")
def reject_generation(scene_id: str, gen_id: str, req: ReviewDecision):
    now = utcnow()
    with db_session() as conn:
        if not conn.execute("SELECT 1 FROM generations WHERE id=? AND scene_id=?", (gen_id, scene_id)).fetchone():
            raise HTTPException(status_code=404, detail="Generation not found")
        conn.execute("UPDATE generations SET status='rejected' WHERE id=?", (gen_id,))
        conn.execute(
            "INSERT INTO reviews (scene_id, generation_id, decision, checklist_json, notes, created_at) VALUES (?, ?, 'rejected', ?, ?, ?)",
            (scene_id, gen_id, json.dumps(req.checklist), req.notes, now),
        )
    return {"status": "rejected"}


# ---------------------------------------------------------------------------
# Post-Production Export (16:9 Episode & 9:16 Shorts)
# ---------------------------------------------------------------------------

class ExportRequest(BaseModel):
    transition_seconds: float = 0.6
    notes: str = ""


def _run_episode_export(job_id: str, episode_id: str, clip_paths: list[pathlib.Path], out_path: pathlib.Path, trans_dur: float, notes: str):
    try:
        tmp_dir = episode_dir(episode_id) / "editing" / f"tmp_{job_id}"
        meta = assemble_clips_balanced(clip_paths, out_path, tmp_dir, trans_dur=trans_dur, vertical_9x16=False)
        shutil.rmtree(tmp_dir, ignore_errors=True)
        now = utcnow()
        exp_id = f"EXP_{uuid.uuid4().hex[:8].upper()}"
        with db_session() as conn:
            conn.execute(
                """INSERT INTO exports (id, episode_id, export_type, file_path, duration_seconds, file_size_bytes, lufs, transition_seconds, scene_count, status, notes, created_at)
                   VALUES (?, ?, 'episode_16x9', ?, ?, ?, ?, ?, ?, 'completed', ?, ?)""",
                (exp_id, episode_id, to_rel_path(out_path), meta["duration_seconds"], meta["file_size_bytes"], meta["lufs"], trans_dur, len(clip_paths), notes, now),
            )
        JOBS[job_id].update({"status": "completed", "export_id": exp_id, "file_path": to_rel_path(out_path), "meta": meta})
    except Exception as exc:
        JOBS[job_id].update({"status": "failed", "error": str(exc)})


@app.post("/api/episodes/{episode_id}/export")
def export_episode(episode_id: str, req: ExportRequest):
    with db_session() as conn:
        ep = row_to_dict(conn.execute("SELECT * FROM episodes WHERE id=?", (episode_id,)).fetchone())
        if not ep:
            raise HTTPException(status_code=404, detail="Episode not found")
        rows = conn.execute(
            """SELECT s.scene_number, g.file_path FROM scenes s
               JOIN generations g ON s.approved_generation_id = g.id
               WHERE s.episode_id = ? ORDER BY s.scene_number""",
            (episode_id,),
        ).fetchall()
    if not rows:
        raise HTTPException(status_code=400, detail="No approved scenes found for export")

    clip_paths = [from_rel_path(r["file_path"]) for r in rows]
    job_id = f"JOB_{uuid.uuid4().hex[:8].upper()}"
    out_path = episode_dir(episode_id) / "final" / f"{episode_id}_{_safe_filename(ep['title'])}_{job_id}.mp4"
    JOBS[job_id] = {"job_id": job_id, "episode_id": episode_id, "type": "episode_16x9", "status": "running", "scene_count": len(clip_paths)}
    EXECUTOR.submit(_run_episode_export, job_id, episode_id, clip_paths, out_path, req.transition_seconds, req.notes)
    return JOBS[job_id]


class ShortCreateRequest(BaseModel):
    title: str
    scene_ids: list[str]
    transition_seconds: float = 0.4
    notes: str = ""


def _run_short_export(job_id: str, episode_id: str, short_id: str, title: str, scene_ids: list[str], clip_paths: list[pathlib.Path], out_path: pathlib.Path, trans_dur: float, notes: str):
    try:
        tmp_dir = episode_dir(episode_id) / "editing" / f"tmp_{job_id}"
        meta = assemble_clips_balanced(clip_paths, out_path, tmp_dir, trans_dur=trans_dur, vertical_9x16=True)
        shutil.rmtree(tmp_dir, ignore_errors=True)
        with db_session() as conn:
            conn.execute(
                "UPDATE shorts SET file_path=?, duration_seconds=?, status='completed' WHERE id=?",
                (to_rel_path(out_path), meta["duration_seconds"], short_id),
            )
        JOBS[job_id].update({"status": "completed", "short_id": short_id, "file_path": to_rel_path(out_path), "meta": meta})
    except Exception as exc:
        with db_session() as conn:
            conn.execute("UPDATE shorts SET status='failed' WHERE id=?", (short_id,))
        JOBS[job_id].update({"status": "failed", "error": str(exc)})


@app.post("/api/episodes/{episode_id}/shorts")
def create_short(episode_id: str, req: ShortCreateRequest):
    if not req.scene_ids:
        raise HTTPException(status_code=400, detail="Select at least one scene")
    with db_session() as conn:
        q = ",".join("?" for _ in req.scene_ids)
        rows = conn.execute(
            f"""SELECT s.id, s.scene_number, g.file_path FROM scenes s
                JOIN generations g ON s.approved_generation_id = g.id
                WHERE s.episode_id = ? AND s.id IN ({q}) ORDER BY s.scene_number""",
            [episode_id, *req.scene_ids],
        ).fetchall()
        if not rows:
            raise HTTPException(status_code=400, detail="Selected scenes have no approved clips")
        short_id = f"SH_{uuid.uuid4().hex[:8].upper()}"
        now = utcnow()
        conn.execute(
            "INSERT INTO shorts (id, episode_id, title, source_scenes_json, status, notes, created_at) VALUES (?, ?, ?, ?, 'rendering', ?, ?)",
            (short_id, episode_id, req.title, json.dumps([r["id"] for r in rows]), req.notes, now),
        )

    clip_paths = [from_rel_path(r["file_path"]) for r in rows]
    job_id = f"JOB_{uuid.uuid4().hex[:8].upper()}"
    out_path = episode_dir(episode_id) / "shorts" / f"{short_id}_{_safe_filename(req.title)}_9x16.mp4"
    JOBS[job_id] = {"job_id": job_id, "episode_id": episode_id, "type": "short_9x16", "status": "running", "short_id": short_id}
    EXECUTOR.submit(_run_short_export, job_id, episode_id, short_id, req.title, req.scene_ids, clip_paths, out_path, req.transition_seconds, req.notes)
    return JOBS[job_id]


@app.get("/api/jobs/{job_id}")
def get_job(job_id: str):
    if job_id not in JOBS:
        raise HTTPException(status_code=404, detail="Job not found")
    return JOBS[job_id]

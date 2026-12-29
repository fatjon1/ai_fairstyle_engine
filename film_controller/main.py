"""FastAPI Application & REST API for the AI Film Production Controller."""

from pathlib import Path
from typing import Any, Dict

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from config import PROVIDER_PRICING
from database import init_db
from schemas import (
    AssembleFilmRequest,
    CharacterCreate,
    CostEstimateRequest,
    EnvironmentCreate,
    FilmCreate,
    SceneCreate,
    ShotCreate,
)
from services.assembler import assemble_film
from services.budget_manager import estimate_generation_cost, get_monthly_budget_summary
from services.continuity_engine import list_series_episodes, seed_season_1_series
from services.flow_packager import assemble_episode_short, compile_season_movie, extract_last_frame
from services.character_service import (
    approve_character,
    create_character,
    create_environment,
    list_characters,
    list_environments,
)
from services.film_workflow import (
    add_shot,
    approve_scene,
    approve_shot,
    create_film,
    create_scene,
    enqueue_shot_generation,
    execute_shot_generation,
    get_film_detail,
    list_films,
    list_generation_history,
)

init_db()

app = FastAPI(title="AI Film Production Controller", version="1.0.0")
STATIC_DIR = Path(__file__).resolve().parent / "static"
STATIC_DIR.mkdir(exist_ok=True)
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.get("/")
def dashboard():
    return FileResponse(str(STATIC_DIR / "index.html"))


@app.get("/api/health")
def health():
    return {"status": "ok", "budget": get_monthly_budget_summary()}


@app.get("/api/providers")
def get_providers():
    return PROVIDER_PRICING


@app.get("/api/budget")
def budget_summary():
    return get_monthly_budget_summary()


@app.post("/api/budget/estimate")
def budget_estimate(req: CostEstimateRequest):
    try:
        return estimate_generation_cost(**req.model_dump())
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/api/history")
def generation_history(limit: int = 50):
    return list_generation_history(limit=limit)


# --- Characters & Environments ---
@app.get("/api/characters")
def api_list_characters():
    return list_characters()


@app.post("/api/characters")
def api_create_character(data: CharacterCreate):
    return create_character(data)


@app.post("/api/characters/{character_id}/approve")
def api_approve_character(character_id: str):
    try:
        return approve_character(character_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.get("/api/environments")
def api_list_environments():
    return list_environments()


@app.post("/api/environments")
def api_create_environment(data: EnvironmentCreate):
    return create_environment(data)


# --- Films, Scenes, Shots ---
@app.get("/api/films")
def api_list_films():
    return list_films()


@app.post("/api/films")
def api_create_film(data: FilmCreate):
    return create_film(data)


@app.get("/api/films/{film_id}")
def api_get_film(film_id: str):
    try:
        return get_film_detail(film_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.post("/api/films/{film_id}/scenes")
def api_create_scene(film_id: str, data: SceneCreate):
    try:
        return create_scene(film_id, data)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.post("/api/scenes/{scene_id}/approve")
def api_approve_scene(scene_id: str):
    try:
        return approve_scene(scene_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.post("/api/scenes/{scene_id}/shots")
def api_add_shot(scene_id: str, data: ShotCreate):
    try:
        return add_shot(scene_id, data)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.post("/api/shots/{shot_id}/approve")
def api_approve_shot(shot_id: str):
    try:
        return approve_shot(shot_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.post("/api/shots/{shot_id}/generate")
async def api_generate_shot(shot_id: str, async_mode: bool = False) -> Dict[str, Any]:
    try:
        if async_mode:
            state = enqueue_shot_generation(shot_id)
            return {"shot_id": shot_id, "queue_state": state}
        return await execute_shot_generation(shot_id)
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except (ValueError, RuntimeError) as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/films/{film_id}/assemble")
async def api_assemble_film(film_id: str, req: AssembleFilmRequest):
    try:
        out_path = await assemble_film(film_id=film_id, **req.model_dump())
        return {"film_id": film_id, "final_render_path": out_path}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# --- Serialized Continuity Engine (Season 1 Shorts -> Long-Form Movie) ---
@app.post("/api/series/seed-s1")
def api_seed_season_1():
    return seed_season_1_series()


@app.get("/api/series/episodes")
def api_list_episodes(series_id: str = "series_brave_baby_s1"):
    return list_series_episodes(series_id=series_id)


@app.post("/api/series/episodes/{episode_num}/last-frame/{shot_num}")
def api_extract_last_frame(episode_num: int, shot_num: int, source_video: str | None = None):
    try:
        return extract_last_frame(episode_num=episode_num, shot_num=shot_num, source_video=source_video)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/series/episodes/{episode_num}/assemble")
def api_assemble_episode(episode_num: int, bg_music: str | None = None):
    try:
        return assemble_episode_short(episode_num=episode_num, bg_music=bg_music)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/series/compile-movie")
def api_compile_season_movie(series_id: str = "series_brave_baby_s1", bg_music: str | None = None):
    try:
        return compile_season_movie(series_id=series_id, bg_music=bg_music)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

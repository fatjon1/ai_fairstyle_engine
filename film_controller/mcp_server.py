"""MCP Server for Antigravity — exposes AI Film Production Controller tools safely."""

from typing import Any, Dict, List

try:
    from mcp.server.mcpserver import MCPServer
except ImportError:
    from mcp.server.fastmcp import FastMCP as MCPServer

from database import init_db
from schemas import CharacterCreate, FilmCreate, SceneCreate, ShotCreate
from services.assembler import assemble_film as _assemble_film
from services.budget_manager import estimate_generation_cost, get_monthly_budget_summary
from services.character_service import (
    approve_character as _approve_character,
    create_character as _create_character,
    list_characters as _list_characters,
)
from services.film_workflow import (
    add_shot as _add_shot,
    approve_scene as _approve_scene,
    approve_shot as _approve_shot,
    create_film as _create_film,
    create_scene as _create_scene,
    execute_shot_generation,
    get_film_detail,
    list_films as _list_films,
    list_generation_history,
)

init_db()
mcp = MCPServer("ai-film-production-controller")


@mcp.tool()
def get_budget_status() -> Dict[str, Any]:
    """Return monthly $50 budget summary, actual spending, remaining balance, and mock mode status."""
    return get_monthly_budget_summary()


@mcp.tool()
def estimate_shot_cost(
    provider: str = "fal_minimax_h3_max",
    resolution: str = "768P",
    duration_sec: int = 5,
    reference_image_count: int = 1,
    has_reference_video: bool = False,
    enable_audio: bool = False,
) -> Dict[str, Any]:
    """Pre-generation cost estimator using verified Kling 4.0 Omni & fal.ai MiniMax H3 Max rates."""
    return estimate_generation_cost(
        provider=provider,
        resolution=resolution,
        duration_sec=duration_sec,
        reference_image_count=reference_image_count,
        has_reference_video=has_reference_video,
        enable_audio=enable_audio,
    )


@mcp.tool()
def create_character(
    name: str,
    physical_description: str,
    face_refs: List[str] | None = None,
    front_ref: str = "",
    profile_ref: str = "",
    full_body_ref: str = "",
) -> Dict[str, Any]:
    """Register a persistent character in the Character Library."""
    return _create_character(
        CharacterCreate(
            name=name,
            physical_description=physical_description,
            face_refs=face_refs or [],
            front_ref=front_ref,
            profile_ref=profile_ref,
            full_body_ref=full_body_ref,
        )
    )


@mcp.tool()
def list_characters() -> List[Dict[str, Any]]:
    """List all persistent characters and their approved reference assets."""
    return _list_characters()


@mcp.tool()
def approve_character(character_id: str) -> Dict[str, Any]:
    """Approve and lock a character's reference assets so they are reused across scenes."""
    return _approve_character(character_id)


@mcp.tool()
def create_film(title: str, budget_usd: float = 15.0, aspect_ratio: str = "16:9", screenplay: str = "") -> Dict[str, Any]:
    """Create a new film project with a Project Bible and per-film budget."""
    return _create_film(
        FilmCreate(title=title, budget_usd=budget_usd, aspect_ratio=aspect_ratio, screenplay=screenplay)
    )


@mcp.tool()
def list_films() -> List[Dict[str, Any]]:
    """List all films and their budgets/progress."""
    return _list_films()


@mcp.tool()
def get_film(film_id: str) -> Dict[str, Any]:
    """Get full film details including all scenes and shots."""
    return get_film_detail(film_id)


@mcp.tool()
def add_scene(film_id: str, scene_number: int, title: str, description: str = "", budget_usd: float = 3.0) -> Dict[str, Any]:
    """Add a scene to a film and write its JSON scene manifest."""
    return _create_scene(film_id, SceneCreate(scene_number=scene_number, title=title, description=description, budget_usd=budget_usd))


@mcp.tool()
def add_shot(
    scene_id: str,
    shot_number: int,
    prompt: str,
    character_ids: List[str] | None = None,
    provider: str = "fal_minimax_h3_max",
    resolution: str = "768P",
    duration_sec: int = 5,
    is_hero_shot: bool = False,
    is_static_local: bool = False,
) -> Dict[str, Any]:
    """Plan a shot inside a scene with automatic cost estimation and approval rules."""
    return _add_shot(
        scene_id,
        ShotCreate(
            shot_number=shot_number,
            prompt=prompt,
            character_ids=character_ids or [],
            provider=provider,
            resolution=resolution,
            duration_sec=duration_sec,
            is_hero_shot=is_hero_shot,
            is_static_local=is_static_local,
        ),
    )


@mcp.tool()
def approve_shot(shot_id: str) -> Dict[str, Any]:
    """Manually approve an expensive or 1080p shot before generation."""
    return _approve_shot(shot_id)


@mcp.tool()
def approve_scene(scene_id: str) -> Dict[str, Any]:
    """Mark a scene as approved."""
    return _approve_scene(scene_id)


@mcp.tool()
async def generate_shot(shot_id: str) -> Dict[str, Any]:
    """Generate a single shot (runs in Mock Mode unless LIVE_API_ENABLED=true)."""
    return await execute_shot_generation(shot_id)


@mcp.tool()
async def assemble_film(film_id: str, voiceover_text: str = "", voice_name: str = "en-US-AvaNeural") -> Dict[str, str]:
    """Assemble all completed shots of a film locally with FFmpeg."""
    out_path = await _assemble_film(film_id=film_id, voiceover_text=voiceover_text, voice_name=voice_name)
    return {"film_id": film_id, "final_render_path": out_path}


@mcp.tool()
def get_generation_history(limit: int = 30) -> List[Dict[str, Any]]:
    """Inspect recent spending ledger and generation logs."""
    return list_generation_history(limit=limit)


if __name__ == "__main__":
    mcp.run()

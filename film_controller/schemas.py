"""Pydantic request/response schemas for the AI Film Production Controller."""

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class CharacterCreate(BaseModel):
    id: Optional[str] = None
    name: str
    physical_description: str
    face_refs: List[str] = Field(default_factory=list)
    front_ref: str = ""
    profile_ref: str = ""
    full_body_ref: str = ""
    clothing_configs: Dict[str, Any] = Field(default_factory=dict)
    voice_profile: Dict[str, Any] = Field(default_factory=dict)
    approved_assets: List[str] = Field(default_factory=list)


class EnvironmentCreate(BaseModel):
    id: Optional[str] = None
    name: str
    description: str
    image_path: str = ""
    is_approved: bool = False


class FilmCreate(BaseModel):
    id: Optional[str] = None
    title: str
    project_bible: Dict[str, Any] = Field(default_factory=dict)
    screenplay: str = ""
    budget_usd: float = Field(default=15.0, ge=0.0, le=50.0)
    aspect_ratio: str = "16:9"


class SceneCreate(BaseModel):
    id: Optional[str] = None
    scene_number: int = Field(ge=1)
    title: str
    description: str = ""
    environment_id: str = ""
    storyboard_image: str = ""
    budget_usd: float = Field(default=3.0, ge=0.0, le=50.0)


class ShotCreate(BaseModel):
    id: Optional[str] = None
    shot_number: int = Field(ge=1)
    prompt: str
    character_ids: List[str] = Field(default_factory=list)
    provider: str = "fal_minimax_h3_max"
    resolution: str = "768P"
    duration_sec: int = Field(default=5, ge=1, le=15)
    aspect_ratio: str = "16:9"
    reference_images: List[str] = Field(default_factory=list)
    reference_video_url: str = ""
    reference_audio_url: str = ""
    enable_audio: bool = False
    is_hero_shot: bool = False
    is_static_local: bool = False


class CostEstimateRequest(BaseModel):
    provider: str
    resolution: str = "768P"
    duration_sec: int = Field(default=5, ge=1, le=15)
    reference_image_count: int = Field(default=1, ge=0)
    has_reference_video: bool = False
    enable_audio: bool = False


class AssembleFilmRequest(BaseModel):
    voiceover_text: str = ""
    voice_name: str = "en-US-AvaNeural"
    music_path: str = ""
    music_volume: float = 0.20
    subtitles_srt: str = ""
    target_aspect_ratio: str = "16:9"
    output_filename: str = ""

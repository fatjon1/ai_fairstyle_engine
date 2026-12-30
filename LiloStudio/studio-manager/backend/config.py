"""Configuration and canonical path helpers for Lilo Studio Manager."""

from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent
STUDIO_MANAGER_DIR = BACKEND_DIR.parent
FRONTEND_DIR = STUDIO_MANAGER_DIR / "frontend"
STUDIO_ROOT = STUDIO_MANAGER_DIR.parent
PROJECTS_DIR = STUDIO_ROOT / "projects"
BACKUPS_DIR = STUDIO_ROOT / "backups"
DB_PATH = STUDIO_ROOT / "lilo_studio.db"

DEFAULT_PROJECT_SLUG = "lilo-wonder-tales"


def project_dir(slug: str = DEFAULT_PROJECT_SLUG) -> Path:
    return PROJECTS_DIR / slug


def universe_dir(slug: str = DEFAULT_PROJECT_SLUG) -> Path:
    return project_dir(slug) / "universe"


def episode_dir(episode_id: str, slug: str = DEFAULT_PROJECT_SLUG) -> Path:
    return project_dir(slug) / "episodes" / episode_id


def scene_dir(episode_id: str, scene_number: int, slug: str = DEFAULT_PROJECT_SLUG) -> Path:
    return episode_dir(episode_id, slug) / "scenes" / f"SC{scene_number:03d}"


def ensure_scene_dirs(episode_id: str, scene_number: int, slug: str = DEFAULT_PROJECT_SLUG) -> Path:
    base = scene_dir(episode_id, scene_number, slug)
    for sub in ("prompt", "references", "generations", "approved", "continuity"):
        (base / sub).mkdir(parents=True, exist_ok=True)
    return base


def ensure_episode_dirs(episode_id: str, slug: str = DEFAULT_PROJECT_SLUG) -> Path:
    base = episode_dir(episode_id, slug)
    for sub in ("script", "scenes", "audio", "editing", "final", "shorts"):
        (base / sub).mkdir(parents=True, exist_ok=True)
    return base


def to_rel_path(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(STUDIO_ROOT.resolve()))
    except ValueError:
        return str(path)


def from_rel_path(rel_path: str) -> Path:
    p = Path(rel_path)
    return p if p.is_absolute() else (STUDIO_ROOT / p)

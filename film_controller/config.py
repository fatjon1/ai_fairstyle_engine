"""Configuration, verified provider pricing, and security settings."""

import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

# Storage directories
DATA_DIR = BASE_DIR / "data"
ASSETS_DIR = BASE_DIR / "assets"
CHARACTERS_DIR = ASSETS_DIR / "characters"
ENVIRONMENTS_DIR = ASSETS_DIR / "environments"
SCENES_DIR = ASSETS_DIR / "scenes"
RENDERS_DIR = ASSETS_DIR / "renders"
MANIFESTS_DIR = BASE_DIR / "manifests"
DAILY_PACKS_DIR = BASE_DIR / "daily_packs"
LOGS_DIR = BASE_DIR / "logs"

for _d in (
    DATA_DIR,
    CHARACTERS_DIR,
    ENVIRONMENTS_DIR,
    SCENES_DIR,
    RENDERS_DIR,
    MANIFESTS_DIR,
    DAILY_PACKS_DIR,
    LOGS_DIR,
):
    _d.mkdir(parents=True, exist_ok=True)

DB_PATH = DATA_DIR / "controller.db"
CSV_LOG_PATH = LOGS_DIR / "generation_log.csv"

# Budget & Safety Rules (guide.md Section 4 & Implementation Rule)
MONTHLY_BUDGET_USD: float = float(os.getenv("MONTHLY_BUDGET_USD", "50.00"))
DEFAULT_MAX_RETRIES: int = int(os.getenv("DEFAULT_MAX_RETRIES", "1"))
MANUAL_APPROVAL_THRESHOLD_USD: float = float(os.getenv("MANUAL_APPROVAL_THRESHOLD_USD", "0.60"))

# Safety switch: keep LIVE_API_ENABLED=false until explicitly approved by user
LIVE_API_ENABLED: bool = os.getenv("LIVE_API_ENABLED", "false").strip().lower() == "true"

# Isolated Provider Credentials (never exposed in AI prompts or API responses)
KLING_API_KEY: str = os.getenv("KLING_API_KEY", "")
KLING_API_BASE_URL: str = os.getenv("KLING_API_BASE_URL", "https://api.klingai.com/v1")
FAL_KEY: str = os.getenv("FAL_KEY", "")
FAL_QUEUE_BASE_URL: str = os.getenv("FAL_QUEUE_BASE_URL", "https://queue.fal.run")

# Verified Provider Pricing Configuration (USD per second of output video)
# Sources verified against official Kling Omni & fal.ai MiniMax H3 Max docs (2026)
PROVIDER_PRICING = {
    "kling_4_omni": {
        "display_name": "Kling 4.0 Omni Reference API",
        "role": "primary",
        "model_id": "kling-4.0-omni",
        "rates_per_sec": {
            "720p": {"silent": 0.084, "audio": 0.112, "ref_video": 0.126},
            "1080p": {"silent": 0.112, "audio": 0.140, "ref_video": 0.168},
        },
        "supported_resolutions": ["720p", "1080p"],
        "min_duration": 3,
        "max_duration": 15,
        "supports_reference_images": True,
        "supports_reference_video": True,
        "supports_voice_profile": True,
    },
    "fal_minimax_h3_max": {
        "display_name": "fal.ai MiniMax H3 Max Reference-to-Video",
        "role": "secondary",
        "endpoint_id": "fal-ai/minimax/h3-max/reference-to-video",
        "rates_per_sec": {
            "480P": 0.05,
            "768P": 0.08,
            "1080P": 0.16,
        },
        "free_reference_tokens": 4096,
        "extra_token_rate_per_1k": 0.02,
        "tokens_per_ref_image": 1024,
        "supported_resolutions": ["480P", "768P", "1080P"],
        "min_duration": 1,
        "max_duration": 15,
        "supports_reference_images": True,
        "supports_reference_video": True,
        "supports_reference_audio": True,
    },
    "local_static_ffmpeg": {
        "display_name": "Local Static Image + Camera Motion (FFmpeg)",
        "role": "local_free",
        "rates_per_sec": {"720p": 0.0, "1080p": 0.0},
        "supported_resolutions": ["720p", "1080p"],
        "min_duration": 1,
        "max_duration": 60,
    },
}

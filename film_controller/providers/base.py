"""Abstract base video provider adapter."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List


@dataclass
class GenerationRequest:
    shot_id: str
    prompt: str
    resolution: str
    duration_sec: int
    aspect_ratio: str = "16:9"
    reference_images: List[str] = field(default_factory=list)
    reference_video_url: str = ""
    reference_audio_url: str = ""
    enable_audio: bool = False
    mode: str = "standard"
    output_dir: Path = Path(".")


@dataclass
class GenerationResult:
    success: bool
    provider: str
    provider_job_id: str
    is_mock: bool
    was_billed: bool
    actual_cost_usd: float
    output_path: str = ""
    payload_sent: Dict[str, Any] = field(default_factory=dict)
    error_message: str = ""


class BaseVideoProvider(ABC):
    name: str = "base"

    @abstractmethod
    def build_payload(self, req: GenerationRequest) -> Dict[str, Any]:
        """Build provider-specific verified JSON payload without secrets."""

    @abstractmethod
    async def submit_and_wait(self, req: GenerationRequest, estimated_cost: float) -> GenerationResult:
        """Submit generation (or return mock result if LIVE_API_ENABLED is false)."""

    @abstractmethod
    async def check_billing_status(self, provider_job_id: str) -> bool:
        """Check whether a previous job was billed before allowing any retry."""

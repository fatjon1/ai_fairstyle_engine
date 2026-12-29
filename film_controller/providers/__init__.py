"""Provider adapters package."""

from providers.base import BaseVideoProvider, GenerationRequest, GenerationResult
from providers.kling_omni import KlingOmniAdapter
from providers.fal_minimax import FalMinimaxH3MaxAdapter

PROVIDER_REGISTRY = {
    "kling_4_omni": KlingOmniAdapter,
    "fal_minimax_h3_max": FalMinimaxH3MaxAdapter,
}


def get_provider(provider_name: str) -> BaseVideoProvider:
    cls = PROVIDER_REGISTRY.get(provider_name)
    if not cls:
        raise ValueError(f"Unknown provider: {provider_name}. Available: {list(PROVIDER_REGISTRY.keys())}")
    return cls()

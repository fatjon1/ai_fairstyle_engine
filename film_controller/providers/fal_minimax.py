"""Secondary Provider: fal.ai MiniMax H3 Max Reference-to-Video Adapter (with safe Mock Mode)."""

import asyncio
import uuid
from typing import Any, Dict

import httpx

from config import FAL_KEY, FAL_QUEUE_BASE_URL, LIVE_API_ENABLED
from providers.base import BaseVideoProvider, GenerationRequest, GenerationResult
from providers.kling_omni import _create_mock_clip


class FalMinimaxH3MaxAdapter(BaseVideoProvider):
    """
    Adapter for fal.ai MiniMax H3 Max Reference-to-Video.
    Verified endpoint: fal-ai/minimax/h3-max/reference-to-video
    Verified schema:
      - prompt, reference_image_urls, reference_video_urls, reference_audio_urls,
        duration (1-15), resolution ("480P"|"768P"|"1080P"), aspect_ratio, enable_sync_mode
    """

    name = "fal_minimax_h3_max"
    endpoint_id = "fal-ai/minimax/h3-max/reference-to-video"

    def build_payload(self, req: GenerationRequest) -> Dict[str, Any]:
        res_upper = req.resolution.upper()
        if res_upper == "720P":
            res_upper = "768P"
        if res_upper not in ("480P", "768P", "1080P"):
            res_upper = "768P"

        payload: Dict[str, Any] = {
            "prompt": req.prompt,
            "duration": max(1, min(15, req.duration_sec)),
            "resolution": res_upper,
            "aspect_ratio": req.aspect_ratio,
            "enable_sync_mode": bool(req.enable_audio),
        }
        if req.reference_images:
            payload["reference_image_urls"] = list(req.reference_images)
        if req.reference_video_url:
            payload["reference_video_urls"] = [req.reference_video_url]
        if req.reference_audio_url:
            payload["reference_audio_urls"] = [req.reference_audio_url]
        return payload

    async def check_billing_status(self, provider_job_id: str) -> bool:
        if not LIVE_API_ENABLED or provider_job_id.startswith("mock_"):
            return False
        if not FAL_KEY:
            return True
        headers = {"Authorization": f"Key {FAL_KEY}"}
        async with httpx.AsyncClient(timeout=20.0) as client:
            resp = await client.get(
                f"{FAL_QUEUE_BASE_URL}/{self.endpoint_id}/requests/{provider_job_id}/status",
                headers=headers,
            )
            if resp.status_code != 200:
                return True
            status = str(resp.json().get("status", "")).upper()
            return status not in ("FAILED", "CANCELLED")

    async def submit_and_wait(self, req: GenerationRequest, estimated_cost: float) -> GenerationResult:
        payload = self.build_payload(req)
        out_file = req.output_dir / f"{req.shot_id}_minimax.mp4"

        if not LIVE_API_ENABLED:
            await asyncio.sleep(0.2)
            _create_mock_clip(str(out_file), req.duration_sec, f"MOCK MINIMAX {req.shot_id}", req.aspect_ratio)
            return GenerationResult(
                success=True,
                provider=self.name,
                provider_job_id=f"mock_fal_{uuid.uuid4().hex[:10]}",
                is_mock=True,
                was_billed=False,
                actual_cost_usd=0.0,
                output_path=str(out_file),
                payload_sent=payload,
            )

        if not FAL_KEY:
            return GenerationResult(
                success=False,
                provider=self.name,
                provider_job_id="",
                is_mock=False,
                was_billed=False,
                actual_cost_usd=0.0,
                payload_sent=payload,
                error_message="FAL_KEY is missing in environment variables.",
            )

        headers = {"Authorization": f"Key {FAL_KEY}", "Content-Type": "application/json"}
        async with httpx.AsyncClient(timeout=60.0) as client:
            resp = await client.post(f"{FAL_QUEUE_BASE_URL}/{self.endpoint_id}", headers=headers, json=payload)
            if resp.status_code >= 400:
                return GenerationResult(
                    success=False,
                    provider=self.name,
                    provider_job_id="",
                    is_mock=False,
                    was_billed=False,
                    actual_cost_usd=0.0,
                    payload_sent=payload,
                    error_message=f"fal.ai HTTP {resp.status_code}: {resp.text[:300]}",
                )
            req_id = resp.json().get("request_id", "")
            status_url = f"{FAL_QUEUE_BASE_URL}/{self.endpoint_id}/requests/{req_id}/status"
            result_url = f"{FAL_QUEUE_BASE_URL}/{self.endpoint_id}/requests/{req_id}"

            for _ in range(120):
                await asyncio.sleep(5.0)
                st = (await client.get(status_url, headers=headers)).json()
                state = str(st.get("status", "")).upper()
                if state == "COMPLETED":
                    res_data = (await client.get(result_url, headers=headers)).json()
                    video_url = res_data["video"]["url"]
                    vid_bytes = await client.get(video_url)
                    out_file.write_bytes(vid_bytes.content)
                    return GenerationResult(
                        success=True,
                        provider=self.name,
                        provider_job_id=req_id,
                        is_mock=False,
                        was_billed=True,
                        actual_cost_usd=estimated_cost,
                        output_path=str(out_file),
                        payload_sent=payload,
                    )
                if state in ("FAILED", "CANCELLED"):
                    return GenerationResult(
                        success=False,
                        provider=self.name,
                        provider_job_id=req_id,
                        is_mock=False,
                        was_billed=False,
                        actual_cost_usd=0.0,
                        payload_sent=payload,
                        error_message=str(st.get("error", f"fal.ai job {state}")),
                    )

        return GenerationResult(
            success=False,
            provider=self.name,
            provider_job_id=req_id,
            is_mock=False,
            was_billed=True,
            actual_cost_usd=0.0,
            payload_sent=payload,
            error_message="fal.ai polling timed out; verify billing before retry.",
        )

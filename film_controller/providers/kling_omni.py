"""Primary Provider: Kling 4.0 Omni Reference API Adapter (with safe Mock Mode)."""

import asyncio
import subprocess
import uuid
from typing import Any, Dict

import httpx

from config import KLING_API_BASE_URL, KLING_API_KEY, LIVE_API_ENABLED
from providers.base import BaseVideoProvider, GenerationRequest, GenerationResult


def _create_mock_clip(output_path: str, duration_sec: int, label: str, aspect_ratio: str) -> None:
    size = "1280x720" if aspect_ratio == "16:9" else "720x1280"
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-f",
            "lavfi",
            "-i",
            f"color=c=0x1e293b:s={size}:d={duration_sec}:r=24",
            "-f",
            "lavfi",
            "-i",
            f"anullsrc=r=44100:cl=stereo:d={duration_sec}",
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-shortest",
            output_path,
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


class KlingOmniAdapter(BaseVideoProvider):
    """
    Adapter for Kling 4.0 Omni Reference API.
    Verified schema:
      - model: "kling-4.0-omni"
      - contents: [{type: "prompt", text}, {id, type: "refer_image", url}, {type: "feature_video", url}]
      - settings: {resolution, duration, aspect_ratio, mode, keep_original_sound}
    """

    name = "kling_4_omni"

    def build_payload(self, req: GenerationRequest) -> Dict[str, Any]:
        contents = []
        prompt_text = req.prompt
        for idx, img_url in enumerate(req.reference_images, start=1):
            ref_id = f"image_{idx}"
            contents.append({"id": ref_id, "type": "refer_image", "url": img_url})
            if f"@{ref_id}" not in prompt_text:
                prompt_text += f" @{ref_id}"

        if req.reference_video_url:
            contents.append({"id": "video_1", "type": "feature_video", "url": req.reference_video_url})

        contents.insert(0, {"type": "prompt", "text": prompt_text})

        res_norm = "1080p" if req.resolution.lower() == "1080p" else "720p"
        return {
            "model": "kling-4.0-omni",
            "contents": contents,
            "settings": {
                "resolution": res_norm,
                "duration": max(3, min(15, req.duration_sec)),
                "aspect_ratio": req.aspect_ratio,
                "mode": "pro" if res_norm == "1080p" else "standard",
                "keep_original_sound": bool(req.enable_audio),
            },
        }

    async def check_billing_status(self, provider_job_id: str) -> bool:
        if not LIVE_API_ENABLED or provider_job_id.startswith("mock_"):
            return False
        if not KLING_API_KEY:
            return True  # fail-safe: assume billed if we cannot verify
        async with httpx.AsyncClient(timeout=20.0) as client:
            resp = await client.get(
                f"{KLING_API_BASE_URL}/videos/omni-video/{provider_job_id}",
                headers={"Authorization": f"Bearer {KLING_API_KEY}"},
            )
            if resp.status_code != 200:
                return True
            data = resp.json()
            status = str(data.get("data", {}).get("task_status", "")).lower()
            # Kling docs: failed/rejected jobs incur zero charges; succeeded/processing may be billed
            return status not in ("failed", "rejected", "canceled")

    async def submit_and_wait(self, req: GenerationRequest, estimated_cost: float) -> GenerationResult:
        payload = self.build_payload(req)
        out_file = req.output_dir / f"{req.shot_id}_kling.mp4"

        if not LIVE_API_ENABLED:
            await asyncio.sleep(0.2)
            _create_mock_clip(str(out_file), req.duration_sec, f"MOCK KLING {req.shot_id}", req.aspect_ratio)
            return GenerationResult(
                success=True,
                provider=self.name,
                provider_job_id=f"mock_kling_{uuid.uuid4().hex[:10]}",
                is_mock=True,
                was_billed=False,
                actual_cost_usd=0.0,
                output_path=str(out_file),
                payload_sent=payload,
            )

        if not KLING_API_KEY:
            return GenerationResult(
                success=False,
                provider=self.name,
                provider_job_id="",
                is_mock=False,
                was_billed=False,
                actual_cost_usd=0.0,
                payload_sent=payload,
                error_message="KLING_API_KEY is missing in environment variables.",
            )

        headers = {"Authorization": f"Bearer {KLING_API_KEY}", "Content-Type": "application/json"}
        async with httpx.AsyncClient(timeout=60.0) as client:
            resp = await client.post(f"{KLING_API_BASE_URL}/videos/omni-video", headers=headers, json=payload)
            if resp.status_code >= 400:
                return GenerationResult(
                    success=False,
                    provider=self.name,
                    provider_job_id="",
                    is_mock=False,
                    was_billed=False,
                    actual_cost_usd=0.0,
                    payload_sent=payload,
                    error_message=f"Kling API HTTP {resp.status_code}: {resp.text[:300]}",
                )
            job_id = resp.json().get("data", {}).get("task_id", "")
            # Poll until complete
            for _ in range(120):
                await asyncio.sleep(5.0)
                poll = await client.get(f"{KLING_API_BASE_URL}/videos/omni-video/{job_id}", headers=headers)
                pdata = poll.json().get("data", {})
                status = str(pdata.get("task_status", "")).lower()
                if status == "succeed":
                    video_url = pdata["task_result"]["videos"][0]["url"]
                    vid_bytes = await client.get(video_url)
                    out_file.write_bytes(vid_bytes.content)
                    return GenerationResult(
                        success=True,
                        provider=self.name,
                        provider_job_id=job_id,
                        is_mock=False,
                        was_billed=True,
                        actual_cost_usd=estimated_cost,
                        output_path=str(out_file),
                        payload_sent=payload,
                    )
                if status in ("failed", "rejected", "canceled"):
                    return GenerationResult(
                        success=False,
                        provider=self.name,
                        provider_job_id=job_id,
                        is_mock=False,
                        was_billed=False,
                        actual_cost_usd=0.0,
                        payload_sent=payload,
                        error_message=pdata.get("task_status_msg", f"Kling task {status}"),
                    )

        return GenerationResult(
            success=False,
            provider=self.name,
            provider_job_id=job_id,
            is_mock=False,
            was_billed=True,
            actual_cost_usd=0.0,
            payload_sent=payload,
            error_message="Kling polling timed out; check billing before retry.",
        )

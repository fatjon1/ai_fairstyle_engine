"""End-to-end verification of the AI Film Production Controller in strict Mock Mode ($0)."""

import asyncio
from pathlib import Path

from fastapi.testclient import TestClient

import main as app_main
import mcp_server
from config import CSV_LOG_PATH, LIVE_API_ENABLED
from database import init_db


def run_tests() -> None:
    assert LIVE_API_ENABLED is False, "LIVE_API_ENABLED must be False during development tests!"
    init_db()
    client = TestClient(app_main.app)

    # 1. Health & Budget ($50 cap)
    r = client.get("/api/budget")
    assert r.status_code == 200
    b = r.json()
    assert b["monthly_budget_usd"] == 50.0
    assert b["actual_spent_usd"] == 0.0
    assert b["live_api_enabled"] is False
    print("[PASS] 1. Budget & Mock Mode safety switch verified")

    # 2. Cost estimation for Kling 4.0 Omni & fal.ai MiniMax H3 Max
    e1 = client.post("/api/budget/estimate", json={"provider": "kling_4_omni", "resolution": "1080p", "duration_sec": 5, "enable_audio": True}).json()
    assert e1["estimated_cost_usd"] == 0.70 and e1["requires_manual_approval"] is True
    e2 = client.post("/api/budget/estimate", json={"provider": "fal_minimax_h3_max", "resolution": "768P", "duration_sec": 5, "reference_image_count": 2}).json()
    assert e2["estimated_cost_usd"] == 0.40 and e2["requires_manual_approval"] is False
    print("[PASS] 2. Provider cost estimator verified (Kling 4.0 Omni & fal.ai MiniMax H3 Max)")

    # 3. Character Library + Approval Lock
    ch = client.post(
        "/api/characters",
        json={
            "name": "Era",
            "physical_description": "6-year-old girl, warm brown eyes, braided hair, royal winter cape",
            "face_refs": ["https://example.com/era_face.jpg"],
            "front_ref": "https://example.com/era_front.jpg",
            "voice_profile": {"voice": "en-US-AvaNeural", "tone": "warm"},
        },
    ).json()
    ch = client.post(f"/api/characters/{ch['id']}/approve").json()
    assert ch["is_approved"] is True and len(ch["approved_assets"]) >= 2
    print(f"[PASS] 3. Character Library & approval lock verified ({ch['id']})")

    # 4. Film + Scene + JSON Manifest
    film = client.post(
        "/api/films",
        json={
            "title": "The Kingdom of Ice and Light",
            "project_bible": {"style": "3D Pixar Cinematic", "palette": "Ice blue & warm gold"},
            "screenplay": "Scene 1: Era discovers the glowing ice palace.",
            "budget_usd": 10.0,
            "aspect_ratio": "16:9",
        },
    ).json()
    scene = client.post(
        f"/api/films/{film['id']}/scenes",
        json={"scene_number": 1, "title": "The Ice Door", "description": "Era steps through the frozen gate.", "budget_usd": 2.0},
    ).json()
    assert Path(scene["manifest_path"]).exists()
    print(f"[PASS] 4. Film, Scene & JSON manifest verified ({scene['manifest_path']})")

    # 5. Hero Shot (Kling 4.0 Omni 1080p) -> must require manual approval first!
    sh1 = client.post(
        f"/api/scenes/{scene['id']}/shots",
        json={
            "shot_number": 1,
            "prompt": "Era looks up at the glowing crystal palace.",
            "character_ids": [ch["id"]],
            "resolution": "1080p",
            "duration_sec": 5,
            "is_hero_shot": True,
        },
    ).json()
    assert sh1["provider"] == "kling_4_omni" and sh1["requires_approval"] is True
    blocked = client.post(f"/api/shots/{sh1['id']}/generate")
    assert blocked.status_code == 403, f"Expected 403 approval block, got {blocked.status_code}"
    client.post(f"/api/shots/{sh1['id']}/approve")
    gen1 = client.post(f"/api/shots/{sh1['id']}/generate").json()
    assert gen1["status"] == "completed" and Path(gen1["output_path"]).exists()
    print(f"[PASS] 5. Manual approval gate + Kling 4.0 Omni mock generation verified ({sh1['id']})")

    # 6. Standard Shot (fal.ai MiniMax H3 Max 768P) + Local Free Static Shot
    sh2 = client.post(
        f"/api/scenes/{scene['id']}/shots",
        json={
            "shot_number": 2,
            "prompt": "Era walks across the snowy bridge.",
            "character_ids": [ch["id"]],
            "provider": "fal_minimax_h3_max",
            "resolution": "768P",
            "duration_sec": 5,
        },
    ).json()
    gen2 = client.post(f"/api/shots/{sh2['id']}/generate").json()
    assert gen2["status"] == "completed" and Path(gen2["output_path"]).exists()

    sh3 = client.post(
        f"/api/scenes/{scene['id']}/shots",
        json={
            "shot_number": 3,
            "prompt": "Establishing shot of snowy mountains.",
            "duration_sec": 3,
            "is_static_local": True,
        },
    ).json()
    gen3 = client.post(f"/api/shots/{sh3['id']}/generate").json()
    assert gen3["status"] == "completed" and gen3["actual_cost_usd"] == 0.0 and Path(gen3["output_path"]).exists()
    print("[PASS] 6. fal.ai MiniMax H3 Max mock + Free Local FFmpeg static motion verified")

    # 7. Hard Budget Block check (per-scene budget $2.00 -> shot costing $2.40 must be blocked)
    sh_over = client.post(
        f"/api/scenes/{scene['id']}/shots",
        json={"shot_number": 4, "prompt": "Over budget shot", "provider": "fal_minimax_h3_max", "resolution": "1080P", "duration_sec": 15},
    ).json()
    client.post(f"/api/shots/{sh_over['id']}/approve")
    over_res = client.post(f"/api/shots/{sh_over['id']}/generate")
    assert over_res.status_code == 403 and "exceeds" in over_res.json()["detail"].lower()
    print("[PASS] 7. Budget enforcement hard-block verified")

    # 8. Local FFmpeg Final Assembly
    asm = client.post(
        f"/api/films/{film['id']}/assemble",
        json={"voiceover_text": "Once upon a time, Era entered the crystal palace.", "target_aspect_ratio": "16:9"},
    ).json()
    assert Path(asm["final_render_path"]).exists() and Path(asm["final_render_path"]).stat().st_size > 1000
    print(f"[PASS] 8. Local FFmpeg Film Assembly verified ({asm['final_render_path']})")

    # 9. CSV Log, Dashboard HTML, and MCP Server
    assert CSV_LOG_PATH.exists() and len(CSV_LOG_PATH.read_text(encoding="utf-8").splitlines()) >= 4
    dash = client.get("/")
    assert dash.status_code == 200 and "AI Film Production Controller" in dash.text
    assert mcp_server.mcp.name == "ai-film-production-controller"
    print("[PASS] 9. CSV log, Dashboard UI, and Antigravity MCP server verified")
    print("\nALL 9 E2E CHECKS PASSED WITH $0.00 ACTUAL SPEND!")


if __name__ == "__main__":
    run_tests()

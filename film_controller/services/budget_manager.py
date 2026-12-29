"""Budget Manager: hard $50/month cap, cost estimation, ledger, and approval rules."""

from typing import Any, Dict, Tuple

from config import (
    LIVE_API_ENABLED,
    MANUAL_APPROVAL_THRESHOLD_USD,
    MONTHLY_BUDGET_USD,
    PROVIDER_PRICING,
)
from database import append_csv_log, current_month_key, get_db, utc_now


def estimate_generation_cost(
    *,
    provider: str,
    resolution: str,
    duration_sec: int,
    reference_image_count: int = 0,
    has_reference_video: bool = False,
    enable_audio: bool = False,
) -> Dict[str, Any]:
    if provider == "local_static_ffmpeg":
        return {
            "provider": provider,
            "estimated_cost_usd": 0.0,
            "requires_manual_approval": False,
            "breakdown": "Free local FFmpeg static camera animation",
        }

    cfg = PROVIDER_PRICING.get(provider)
    if not cfg:
        raise ValueError(f"Unsupported provider for pricing: {provider}")

    if provider == "kling_4_omni":
        res_key = "1080p" if resolution.lower() == "1080p" else "720p"
        tier_rates = cfg["rates_per_sec"][res_key]
        if has_reference_video:
            rate = tier_rates["ref_video"]
            tier_label = "ref_video"
        elif enable_audio:
            rate = tier_rates["audio"]
            tier_label = "audio"
        else:
            rate = tier_rates["silent"]
            tier_label = "silent"
        cost = round(rate * duration_sec, 4)
        breakdown = f"{duration_sec}s @ ${rate:.3f}/s ({res_key}, {tier_label})"
    elif provider == "fal_minimax_h3_max":
        res_key = resolution.upper()
        if res_key == "720P":
            res_key = "768P"
        if res_key not in cfg["rates_per_sec"]:
            res_key = "768P"
        rate = cfg["rates_per_sec"][res_key]
        base_cost = rate * duration_sec
        ref_tokens = reference_image_count * cfg["tokens_per_ref_image"]
        extra_tokens = max(0, ref_tokens - cfg["free_reference_tokens"])
        token_cost = (extra_tokens / 1000.0) * cfg["extra_token_rate_per_1k"]
        cost = round(base_cost + token_cost, 4)
        breakdown = f"{duration_sec}s @ ${rate:.3f}/s ({res_key}) + {extra_tokens} extra ref tokens (${token_cost:.4f})"
    else:
        raise ValueError(f"No estimator for provider: {provider}")

    requires_approval = cost >= MANUAL_APPROVAL_THRESHOLD_USD or resolution.lower() == "1080p"
    return {
        "provider": provider,
        "estimated_cost_usd": cost,
        "requires_manual_approval": requires_approval,
        "breakdown": breakdown,
    }


def get_monthly_budget_summary(month_key: str | None = None) -> Dict[str, Any]:
    mkey = month_key or current_month_key()
    with get_db() as conn:
        row = conn.execute(
            """
            SELECT
                COALESCE(SUM(CASE WHEN is_mock = 0 AND was_billed = 1 THEN actual_usd ELSE 0 END), 0.0) AS actual_spent,
                COALESCE(SUM(CASE WHEN is_mock = 1 THEN estimated_usd ELSE 0 END), 0.0) AS mock_estimated,
                COUNT(*) AS total_events
            FROM spending_ledger
            WHERE month_key = ?
            """,
            (mkey,),
        ).fetchone()
    actual_spent = round(float(row["actual_spent"]), 4)
    remaining = round(max(0.0, MONTHLY_BUDGET_USD - actual_spent), 4)
    return {
        "month": mkey,
        "monthly_budget_usd": MONTHLY_BUDGET_USD,
        "actual_spent_usd": actual_spent,
        "remaining_balance_usd": remaining,
        "mock_simulated_usd": round(float(row["mock_estimated"]), 4),
        "total_ledger_events": int(row["total_events"]),
        "live_api_enabled": LIVE_API_ENABLED,
        "approval_threshold_usd": MANUAL_APPROVAL_THRESHOLD_USD,
    }


def check_budget_before_generation(film_id: str, scene_id: str, estimated_cost: float) -> Tuple[bool, str]:
    summary = get_monthly_budget_summary()
    if estimated_cost > summary["remaining_balance_usd"]:
        return (
            False,
            f"Blocked: estimated cost (${estimated_cost:.2f}) exceeds remaining monthly budget (${summary['remaining_balance_usd']:.2f} of ${MONTHLY_BUDGET_USD:.2f}).",
        )

    with get_db() as conn:
        film = conn.execute("SELECT budget_usd, spent_usd FROM films WHERE id = ?", (film_id,)).fetchone()
        if film and (film["spent_usd"] + estimated_cost) > film["budget_usd"]:
            return (
                False,
                f"Blocked: exceeds per-film budget (${film['spent_usd']:.2f} + ${estimated_cost:.2f} > ${film['budget_usd']:.2f}).",
            )
        scene = conn.execute("SELECT budget_usd, spent_usd FROM scenes WHERE id = ?", (scene_id,)).fetchone()
        if scene and (scene["spent_usd"] + estimated_cost) > scene["budget_usd"]:
            return (
                False,
                f"Blocked: exceeds per-scene budget (${scene['spent_usd']:.2f} + ${estimated_cost:.2f} > ${scene['budget_usd']:.2f}).",
            )
    return True, "OK"


def record_ledger_entry(
    *,
    film_id: str,
    scene_id: str,
    shot_id: str,
    provider: str,
    operation: str,
    estimated_usd: float,
    actual_usd: float,
    was_billed: bool,
    is_mock: bool,
    status: str,
    notes: str = "",
) -> None:
    mkey = current_month_key()
    with get_db() as conn:
        conn.execute(
            """
            INSERT INTO spending_ledger
            (month_key, film_id, scene_id, shot_id, provider, operation, estimated_usd, actual_usd, was_billed, is_mock, notes, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                mkey,
                film_id,
                scene_id,
                shot_id,
                provider,
                operation,
                estimated_usd,
                actual_usd,
                int(was_billed),
                int(is_mock),
                notes,
                utc_now(),
            ),
        )
        if was_billed and not is_mock and actual_usd > 0:
            conn.execute("UPDATE films SET spent_usd = spent_usd + ?, updated_at = ? WHERE id = ?", (actual_usd, utc_now(), film_id))
            conn.execute("UPDATE scenes SET spent_usd = spent_usd + ?, updated_at = ? WHERE id = ?", (actual_usd, utc_now(), scene_id))

    append_csv_log(
        film_id=film_id,
        scene_id=scene_id,
        shot_id=shot_id,
        provider=provider,
        operation=operation,
        estimated_usd=estimated_usd,
        actual_usd=actual_usd,
        was_billed=was_billed,
        is_mock=is_mock,
        status=status,
        notes=notes,
    )

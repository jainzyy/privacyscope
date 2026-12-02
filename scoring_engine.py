"""Deterministic DS-PSI scoring engine for PrivacyScope."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

DATA_PATH = Path(__file__).parent / "data" / "indicators.json"


def load_framework(path: Path = DATA_PATH) -> dict[str, Any]:
    """Load the 30-indicator master framework JSON."""
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def get_rating_band(score_5: float, bands: list[dict[str, Any]]) -> str:
    """Map a 0-5 DS-PSI score to its qualitative rating band."""
    for band in bands:
        if band["min"] <= score_5 <= band["max"] + 1e-9:
            return band["label"]
    return "Unclassified"


def compute_ds_psi(
    indicators: list[dict[str, Any]],
    scores: dict[str, float | None],
    custom_weights: dict[str, float] | None = None,
) -> dict[str, Any]:
    """Compute DS-PSI out of 5, score out of 100, and evidence coverage %.

    Indicators with score None ('NE' - Not Evaluated) are excluded from both
    numerator and denominator so missing evidence never silently becomes zero.
    """
    weighted_sum = 0.0
    evaluated_weight = 0.0
    total_possible_weight = 0.0

    for ind in indicators:
        w = custom_weights[ind["id"]] if custom_weights else float(ind["weight"])
        total_possible_weight += w
        s = scores.get(ind["id"])
        if s is None:
            continue
        clamped = max(0.0, min(5.0, float(s)))
        weighted_sum += (clamped / 5.0) * w
        evaluated_weight += w

    if evaluated_weight <= 0:
        return {"score_5": 0.0, "score_100": 0.0, "coverage_pct": 0.0}

    score_100 = (weighted_sum / evaluated_weight) * 100.0
    score_5 = score_100 / 20.0
    coverage_pct = (evaluated_weight / total_possible_weight) * 100.0 if total_possible_weight else 0.0
    return {
        "score_5": round(score_5, 2),
        "score_100": round(score_100, 1),
        "coverage_pct": round(coverage_pct, 1),
    }


def compute_dimension_breakdown(
    framework: dict[str, Any],
    scores: dict[str, float | None],
    custom_weights: dict[str, float] | None = None,
) -> list[dict[str, Any]]:
    """Calculate DS-PSI (0-5) and percentage for each of the 8 dimensions."""
    indicators = framework["indicators"]
    rows = []
    for dim in framework["dimensions"]:
        dim_inds = [i for i in indicators if i["dimension_id"] == dim["id"]]
        res = compute_ds_psi(dim_inds, scores, custom_weights=custom_weights)
        rows.append({
            "dimension_id": dim["id"],
            "dimension_name": dim["name"],
            "weight": dim["weight"],
            "score_5": res["score_5"],
            "score_100": res["score_100"],
            "coverage_pct": res["coverage_pct"],
        })
    return rows


def extract_profile_scores(
    indicators: list[dict[str, Any]], platform: str, state: str
) -> dict[str, float | None]:
    """Extract score dict for (platform, state) where state in {'default', 'hardened'}."""
    key = f"{platform}_{state}"
    return {ind["id"]: ind[key] for ind in indicators}


def simulate_toggled_scores(
    framework: dict[str, Any],
    platform: str,
    active_toggle_ids: set[str],
) -> dict[str, float]:
    """Compute indicator scores dynamically from default + active UI toggles.

    Architecture-only indicators (configurable=False) never change when UI toggles
    are flipped, preserving methodological separation between UI controls and backend architecture.
    """
    indicators = framework["indicators"]
    scores: dict[str, float] = {
        ind["id"]: float(ind[f"{platform}_default"]) for ind in indicators
    }
    by_id = {ind["id"]: ind for ind in indicators}

    for toggle in framework["toggles"]:
        if toggle["platform"] != platform or toggle["id"] not in active_toggle_ids:
            continue
        for ind_id, delta in toggle["affected_indicators"].items():
            ind = by_id[ind_id]
            if not ind["configurable"]:
                continue
            cap = float(ind[f"{platform}_hardened"])
            scores[ind_id] = min(cap, scores[ind_id] + float(delta))
    return scores


def run_sensitivity_analysis(framework: dict[str, Any]) -> list[dict[str, Any]]:
    """Test whether platform rankings hold across 4 alternative dimension weighting schemes."""
    indicators = framework["indicators"]
    dim_schemes: dict[str, dict[str, float]] = {
        "Baseline (DS-PSI 100-pt)": {d["id"]: float(d["weight"]) for d in framework["dimensions"]},
        "Equal Dimension Weights": {d["id"]: 12.5 for d in framework["dimensions"]},
        "Crypto & Security Heavy": {"D": 10, "E": 35, "M": 10, "A": 15, "U": 10, "R": 10, "T": 5, "G": 5},
        "Metadata & Governance Heavy": {"D": 20, "E": 10, "M": 25, "A": 5, "U": 10, "R": 5, "T": 10, "G": 15},
        "User-Control & Backup Heavy": {"D": 10, "E": 15, "M": 10, "A": 15, "U": 25, "R": 15, "T": 5, "G": 5},
    }

    dim_base_totals = {d["id"]: float(d["weight"]) for d in framework["dimensions"]}
    results = []

    for scheme_name, target_dim_weights in dim_schemes.items():
        ind_weights = {
            ind["id"]: (float(ind["weight"]) / dim_base_totals[ind["dimension_id"]]) * target_dim_weights[ind["dimension_id"]]
            for ind in indicators
        }
        s_def = compute_ds_psi(indicators, extract_profile_scores(indicators, "signal", "default"), ind_weights)["score_5"]
        s_hrd = compute_ds_psi(indicators, extract_profile_scores(indicators, "signal", "hardened"), ind_weights)["score_5"]
        w_def = compute_ds_psi(indicators, extract_profile_scores(indicators, "whatsapp", "default"), ind_weights)["score_5"]
        w_hrd = compute_ds_psi(indicators, extract_profile_scores(indicators, "whatsapp", "hardened"), ind_weights)["score_5"]
        results.append({
            "scheme": scheme_name,
            "signal_default": s_def,
            "signal_hardened": s_hrd,
            "whatsapp_default": w_def,
            "whatsapp_hardened": w_hrd,
            "signal_uplift": round(s_hrd - s_def, 2),
            "whatsapp_uplift": round(w_hrd - w_def, 2),
            "default_leader": "Signal" if s_def >= w_def else "WhatsApp",
            "hardened_leader": "Signal" if s_hrd >= w_hrd else "WhatsApp",
        })
    return results


def compute_all_profiles(framework: dict[str, Any]) -> dict[str, Any]:
    """Return full baseline summary for all 4 configurations and uplifts."""
    indicators = framework["indicators"]
    bands = framework["metadata"]["rating_bands_5"]
    summary: dict[str, Any] = {}

    for plat in ("signal", "whatsapp"):
        for state in ("default", "hardened"):
            scores = extract_profile_scores(indicators, plat, state)
            overall = compute_ds_psi(indicators, scores)
            dims = compute_dimension_breakdown(framework, scores)
            summary[f"{plat}_{state}"] = {
                **overall,
                "band": get_rating_band(overall["score_5"], bands),
                "dimensions": dims,
            }

    summary["signal_uplift_5"] = round(summary["signal_hardened"]["score_5"] - summary["signal_default"]["score_5"], 2)
    summary["whatsapp_uplift_5"] = round(summary["whatsapp_hardened"]["score_5"] - summary["whatsapp_default"]["score_5"], 2)
    return summary

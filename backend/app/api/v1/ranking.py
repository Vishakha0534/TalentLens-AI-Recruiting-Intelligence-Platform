"""Real ranking API endpoints – backed by RankingEngine + DatasetLoader."""
from __future__ import annotations

import logging
from typing import Any, Dict

from fastapi import APIRouter, HTTPException

from backend.agents.ranking_engine import RankingEngine
from backend.services.dataset_loader import get_dataset_loader

router = APIRouter(prefix="/rankings", tags=["rankings"])
logger = logging.getLogger(__name__)


def _get_engine() -> RankingEngine:
    """Build a RankingEngine from the loaded dataset."""
    loader = get_dataset_loader()
    jd = loader.get_job_description()
    if not jd:
        raise HTTPException(
            status_code=503,
            detail="Job description not loaded. Reload the dataset first at /api/v1/ingestion/reload.",
        )
    return RankingEngine(jd)


def _get_ranked(ranking_id: int, top_n: int = 100) -> list[Dict[str, Any]]:
    """Return a fully-ranked list of candidates from the dataset."""
    loader = get_dataset_loader()
    candidates = loader.get_candidates()
    if not candidates:
        raise HTTPException(
            status_code=503,
            detail="No candidates loaded. Upload a dataset or reload from /api/v1/ingestion/reload.",
        )
    engine = _get_engine()
    return engine.rank_candidates(candidates, top_n=top_n)


# ---------------------------------------------------------------------------
# GET /rankings/{ranking_id}/top
# ---------------------------------------------------------------------------
@router.get("/{ranking_id}/top")
def get_top_candidates(ranking_id: int, top_n: int = 100):
    """Return the top-ranked candidates for a given ranking job."""
    ranked = _get_ranked(ranking_id, top_n=top_n)

    top_candidates = []
    for item in ranked:
        explain = item.get("details", {})
        strengths = explain.get("strengths", [])
        gaps = explain.get("gaps", [])
        top_candidates.append({
            "candidate_id": item["candidate_id"],
            "rank": item["rank"],
            "score": item["score"],
            "is_honeypot": item.get("is_honeypot", False),
            "top_strength": strengths[0] if strengths else "—",
            "top_gap": gaps[0] if gaps else "—",
            "reasoning": item.get("reasoning", ""),
        })

    loader = get_dataset_loader()
    stats = loader.get_stats()

    return {
        "ranking_id": ranking_id,
        "top_candidates": top_candidates,
        "pipeline_stats": {
            "total_candidates": stats.total_candidates,
            "valid_candidates": stats.valid_candidates,
            "honeypot_count": stats.honeypot_count,
        },
    }


# ---------------------------------------------------------------------------
# GET /rankings/{ranking_id}/candidates/{cand_id}/report
# ---------------------------------------------------------------------------
@router.get("/{ranking_id}/candidates/{cand_id}/report")
def get_candidate_report(ranking_id: int, cand_id: str):
    """Return the full evaluation report for a specific candidate."""
    ranked = _get_ranked(ranking_id)
    total = len(ranked)

    # Find the item for this candidate
    item = next((r for r in ranked if r["candidate_id"] == cand_id), None)
    if not item:
        raise HTTPException(status_code=404, detail=f"Candidate {cand_id} not found in ranking.")

    eval_details: dict = item.get("evaluation_details", {})
    details: dict = item.get("details", {})

    return {
        "candidate_id": cand_id,
        "rank": item["rank"],
        "overall_score": item["score"],
        "total_candidates": total,
        "is_honeypot": item.get("is_honeypot", False),
        "scoring_summary": {
            "dimension_scores": details.get("dimension_scores", {}),
            "weights_applied": details.get("weights_applied", {}),
        },
        "sub_scores": details.get("sub_scores", {}),
        "behavioral_details": details.get("behavioral_details", {}),
        "semantic_details": details.get("semantic_details", {}),
        "explainability": {
            "strengths": details.get("strengths", []),
            "gaps": details.get("gaps", []),
            "risk_red_flags": details.get("risk_red_flags", []),
            "recommendation_rationale": details.get("recommendation_rationale", ""),
        },
    }


# ---------------------------------------------------------------------------
# GET /rankings/{ranking_id}/delta/{cand1}/{cand2}
# ---------------------------------------------------------------------------
@router.get("/{ranking_id}/delta/{cand1}/{cand2}")
def get_delta(ranking_id: int, cand1: str, cand2: str):
    """Return a dimensional delta comparison between two candidates."""
    ranked = _get_ranked(ranking_id)

    item_a = next((r for r in ranked if r["candidate_id"] == cand1), None)
    item_b = next((r for r in ranked if r["candidate_id"] == cand2), None)

    if not item_a:
        raise HTTPException(status_code=404, detail=f"Candidate {cand1} not found.")
    if not item_b:
        raise HTTPException(status_code=404, detail=f"Candidate {cand2} not found.")

    dims_a = item_a.get("details", {}).get("dimension_scores", {})
    dims_b = item_b.get("details", {}).get("dimension_scores", {})

    deltas: Dict[str, Any] = {}
    all_dims = set(dims_a) | set(dims_b)
    for dim in sorted(all_dims):
        a_val = dims_a.get(dim, 0.0)
        b_val = dims_b.get(dim, 0.0)
        raw_delta = a_val - b_val
        if abs(raw_delta) < 0.02:
            winner = "tie"
        elif raw_delta > 0:
            winner = "A"
        else:
            winner = "B"
        deltas[dim] = {
            "a": round(a_val, 4),
            "b": round(b_val, 4),
            "raw_delta": round(abs(raw_delta), 4),
            "winner": winner,
        }

    score_a = item_a["score"]
    score_b = item_b["score"]
    winner_overall = (
        cand1 if score_a > score_b else (cand2 if score_b > score_a else "Tie")
    )

    summary = (
        f"{winner_overall} leads overall with a composite score of "
        f"{(max(score_a, score_b) * 100):.1f}% vs "
        f"{(min(score_a, score_b) * 100):.1f}%."
    )

    return {
        "candidate_a": cand1,
        "candidate_b": cand2,
        "score_a": score_a,
        "score_b": score_b,
        "deltas": deltas,
        "summary": summary,
        "winner": winner_overall,
    }


# ---------------------------------------------------------------------------
# GET /rankings/{ranking_id}/summary
# ---------------------------------------------------------------------------
@router.get("/{ranking_id}/summary")
def get_ranking_summary(ranking_id: int):
    """Return a high-level recruiter summary for the ranking job."""
    ranked = _get_ranked(ranking_id)
    loader = get_dataset_loader()
    stats = loader.get_stats()

    honeypots = [r for r in ranked if r.get("is_honeypot")]
    valid = [r for r in ranked if not r.get("is_honeypot")]
    top5 = valid[:5]

    # Aggregate dimension scores across valid candidates
    all_dims: Dict[str, list] = {}
    for item in valid:
        for dim, val in item.get("details", {}).get("dimension_scores", {}).items():
            all_dims.setdefault(dim, []).append(val)
    avg_dims = {dim: round(sum(vals) / len(vals), 4) for dim, vals in all_dims.items()}

    return {
        "ranking_id": ranking_id,
        "total_evaluated": stats.total_candidates,
        "valid_candidates": stats.valid_candidates,
        "honeypot_count": stats.honeypot_count,
        "top_5": [
            {
                "rank": r["rank"],
                "candidate_id": r["candidate_id"],
                "score": r["score"],
                "reasoning": r.get("reasoning", ""),
            }
            for r in top5
        ],
        "average_dimension_scores": avg_dims,
        "score_distribution": {
            "excellent": len([r for r in valid if r["score"] >= 0.75]),
            "good": len([r for r in valid if 0.5 <= r["score"] < 0.75]),
            "moderate": len([r for r in valid if 0.3 <= r["score"] < 0.5]),
            "poor": len([r for r in valid if r["score"] < 0.3]),
        },
    }

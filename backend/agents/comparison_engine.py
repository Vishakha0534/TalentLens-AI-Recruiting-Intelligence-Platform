"""Comparison Engine: head-to-head and multi-candidate comparison with delta analysis."""
from __future__ import annotations
import logging
from typing import Any, Dict, List

logger = logging.getLogger(__name__)

DIMENSION_LABELS = {
    "technical_fit": "Technical Fit",
    "experience": "Experience",
    "career_growth": "Career Growth",
    "achievements": "Achievements",
    "behavior_signals": "Behavior Signals",
    "risk": "Risk (Inverted)",
    "location": "Location",
    "availability": "Availability",
    "semantic_similarity": "Semantic Similarity",
    "role_context": "Role Context",
}


class ComparisonEngine:
    """Produces side-by-side comparisons and delta analysis between candidates."""

    def compare(
        self,
        evaluations: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """Compare 2–10 candidate evaluations side-by-side.

        Args:
            evaluations: list of evaluation dicts returned by RankingEngine.evaluate_candidate()

        Returns:
            Comparison matrix with per-dimension winner and recommendation.
        """
        if len(evaluations) < 2:
            raise ValueError("At least 2 candidates are required for comparison")
        if len(evaluations) > 10:
            evaluations = evaluations[:10]

        candidates_matrix = []
        for ev in evaluations:
            dim_scores = ev.get("dimension_scores", {})
            candidates_matrix.append({
                "candidate_id": ev["candidate_id"],
                "overall_score": ev["overall_score"],
                "confidence_score": ev.get("confidence_score", 0),
                "is_honeypot": ev.get("is_honeypot", False),
                "dimension_scores": dim_scores,
                "strengths": ev.get("explainability", {}).get("strengths", []),
                "gaps": ev.get("explainability", {}).get("gaps", []),
            })

        # Determine winner per dimension
        dimension_winners = {}
        for dim in DIMENSION_LABELS:
            best_id = None
            best_score = -1.0
            for cm in candidates_matrix:
                dim_val = cm["dimension_scores"].get(dim, 0.0)
                if dim_val > best_score:
                    best_score = dim_val
                    best_id = cm["candidate_id"]
            dimension_winners[dim] = {
                "winner": best_id,
                "score": round(best_score, 4),
                "label": DIMENSION_LABELS[dim],
            }

        # Overall recommendation
        sorted_by_score = sorted(candidates_matrix, key=lambda x: -x["overall_score"])
        top = sorted_by_score[0]
        runner = sorted_by_score[1] if len(sorted_by_score) > 1 else None

        if runner:
            gap = top["overall_score"] - runner["overall_score"]
            if gap > 0.15:
                recommendation = (
                    f"{top['candidate_id']} is the clear frontrunner, leading by "
                    f"{round(gap * 100, 1)} points overall."
                )
            elif gap > 0.05:
                recommendation = (
                    f"{top['candidate_id']} leads narrowly over {runner['candidate_id']}. "
                    f"Consider interview performance as the differentiator."
                )
            else:
                recommendation = (
                    f"{top['candidate_id']} and {runner['candidate_id']} are virtually tied. "
                    f"Deep-dive interviews recommended for both."
                )
        else:
            recommendation = f"{top['candidate_id']} is the sole candidate."

        return {
            "candidates": candidates_matrix,
            "dimension_winners": dimension_winners,
            "overall_ranking": [
                {"candidate_id": c["candidate_id"], "score": c["overall_score"]}
                for c in sorted_by_score
            ],
            "recommendation": recommendation,
        }

    def delta_analysis(
        self,
        eval_a: Dict[str, Any],
        eval_b: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Compute signed deltas between two candidate evaluations.

        Positive delta means candidate A outperforms candidate B on that dimension.
        """
        dims_a = eval_a.get("dimension_scores", {})
        dims_b = eval_b.get("dimension_scores", {})

        deltas = {}
        a_leads = []
        b_leads = []

        for dim, label in DIMENSION_LABELS.items():
            score_a = dims_a.get(dim, 0.0)
            score_b = dims_b.get(dim, 0.0)
            delta = round(score_a - score_b, 4)
            deltas[dim] = {
                "label": label,
                "candidate_a_score": round(score_a, 4),
                "candidate_b_score": round(score_b, 4),
                "delta": delta,
                "advantage": eval_a["candidate_id"] if delta > 0 else (
                    eval_b["candidate_id"] if delta < 0 else "Tied"
                ),
            }
            if delta > 0.01:
                a_leads.append(f"{label} (+{round(delta * 100, 1)}pts)")
            elif delta < -0.01:
                b_leads.append(f"{label} (+{round(abs(delta) * 100, 1)}pts)")

        overall_delta = round(
            eval_a["overall_score"] - eval_b["overall_score"], 4
        )

        # Natural language summary
        if overall_delta > 0.1:
            summary = (
                f"{eval_a['candidate_id']} significantly outperforms {eval_b['candidate_id']} "
                f"(+{round(overall_delta * 100, 1)}pts overall)."
            )
        elif overall_delta > 0:
            summary = (
                f"{eval_a['candidate_id']} has a slight edge over {eval_b['candidate_id']} "
                f"(+{round(overall_delta * 100, 1)}pts overall)."
            )
        elif overall_delta < -0.1:
            summary = (
                f"{eval_b['candidate_id']} significantly outperforms {eval_a['candidate_id']} "
                f"(+{round(abs(overall_delta) * 100, 1)}pts overall)."
            )
        elif overall_delta < 0:
            summary = (
                f"{eval_b['candidate_id']} has a slight edge over {eval_a['candidate_id']} "
                f"(+{round(abs(overall_delta) * 100, 1)}pts overall)."
            )
        else:
            summary = f"{eval_a['candidate_id']} and {eval_b['candidate_id']} are evenly matched."

        return {
            "candidate_a": eval_a["candidate_id"],
            "candidate_b": eval_b["candidate_id"],
            "overall_delta": overall_delta,
            "dimension_deltas": deltas,
            "a_leads_in": a_leads,
            "b_leads_in": b_leads,
            "summary": summary,
        }

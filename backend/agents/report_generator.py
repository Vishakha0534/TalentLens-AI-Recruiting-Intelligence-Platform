"""Report Generator: produces structured evaluation reports for candidates and ranking batches."""
from __future__ import annotations
import logging
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


class ReportGenerator:
    """Generates structured JSON evaluation reports."""

    def generate_candidate_report(
        self,
        eval_result: Dict[str, Any],
        rank: int,
        total: int,
        interview_reco: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Generate a full evaluation report for a single candidate.

        Combines eval results, explainability, and optional interview recommendation
        into a single structured report document.
        """
        sub = eval_result.get("sub_agents", {})
        explain = eval_result.get("explainability", {})
        dims = eval_result.get("dimension_scores", {})

        report = {
            "report_type": "candidate_evaluation",
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "candidate_id": eval_result["candidate_id"],
            "rank": rank,
            "total_candidates": total,
            "overall_score": eval_result["overall_score"],
            "confidence_score": eval_result.get("confidence_score", 0),
            "is_honeypot": eval_result.get("is_honeypot", False),
            "scoring_summary": {
                "dimension_scores": dims,
                "weights_applied": eval_result.get("weights_applied", {}),
                "top_dimension": max(dims, key=dims.get) if dims else None,
                "weakest_dimension": min(dims, key=dims.get) if dims else None,
            },
            "technical_assessment": {
                "score": sub.get("technical", {}).get("score", 0),
                "matched_required": sub.get("technical", {}).get("matched_required", []),
                "missing_required": sub.get("technical", {}).get("missing_required", []),
                "matched_preferred": sub.get("technical", {}).get("matched_preferred", []),
            },
            "experience_assessment": {
                "score": sub.get("experience", {}).get("score", 0),
                "years_of_experience": sub.get("experience", {}).get("years_of_experience", 0),
                "min_required": sub.get("experience", {}).get("min_experience_required", 0),
                "seniority_detected": sub.get("experience", {}).get("detected_seniority_title", []),
            },
            "achievement_assessment": {
                "score": sub.get("achievements", {}).get("score", 0),
                "action_verbs_count": sub.get("achievements", {}).get("action_verbs_count", 0),
                "quantified_metrics_count": sub.get("achievements", {}).get("quantified_metrics_count", 0),
                "highlights": sub.get("achievements", {}).get("achievement_highlights", []),
            },
            "growth_assessment": {
                "score": sub.get("growth", {}).get("score", 0),
                "promotions": sub.get("growth", {}).get("promotions_count", 0),
                "avg_tenure_months": sub.get("growth", {}).get("avg_tenure_months", 0),
            },
            "risk_assessment": {
                "score": sub.get("risk", {}).get("score", 0),
                "is_honeypot": sub.get("risk", {}).get("is_honeypot", False),
                "honeypot_reasons": sub.get("risk", {}).get("honeypot_reasons", []),
                "is_job_hopper": sub.get("risk", {}).get("is_job_hopper", False),
                "career_gaps": sub.get("risk", {}).get("career_gaps", []),
            },
            "location_assessment": {
                "score": sub.get("location", {}).get("score", 0),
                "is_exact_match": sub.get("location", {}).get("is_exact_match", False),
                "reason": sub.get("location", {}).get("reason", ""),
            },
            "availability_assessment": {
                "score": sub.get("availability", {}).get("score", 0),
                "notice_period_days": sub.get("availability", {}).get("notice_period_days", 0),
                "open_to_work": sub.get("availability", {}).get("open_to_work"),
            },
            "semantic_similarity": eval_result.get("semantic_details", {}).get("similarity_score", 0),
            "role_context_score": eval_result.get("role_context_details", {}).get("score", 0),
            "explainability": {
                "strengths": explain.get("strengths", []),
                "gaps": explain.get("gaps", []),
                "risk_red_flags": explain.get("risk_red_flags", []),
                "recommendation_rationale": explain.get("recommendation_rationale", ""),
            },
        }

        if interview_reco:
            report["interview_recommendation"] = interview_reco

        return report

    def generate_batch_report(
        self,
        ranked_results: List[Dict[str, Any]],
        recruiter_summary: Optional[Dict[str, Any]] = None,
        weights_applied: Optional[Dict[str, float]] = None,
    ) -> Dict[str, Any]:
        """Generate a batch ranking report with summary stats and per-candidate snapshots."""
        total = len(ranked_results)
        scores = [r["score"] for r in ranked_results]
        honeypots = sum(1 for r in ranked_results if r.get("is_honeypot", False))

        candidate_snapshots = []
        for r in ranked_results[:100]:  # Cap at Top-100 for report
            ev = r.get("evaluation_details", {})
            explain = ev.get("explainability", {})
            candidate_snapshots.append({
                "candidate_id": r["candidate_id"],
                "rank": r["rank"],
                "score": r["score"],
                "is_honeypot": r.get("is_honeypot", False),
                "top_strength": explain.get("strengths", ["N/A"])[0] if explain.get("strengths") else "N/A",
                "top_gap": explain.get("gaps", ["N/A"])[0] if explain.get("gaps") else "N/A",
                "rationale": explain.get("recommendation_rationale", ""),
            })

        return {
            "report_type": "batch_ranking",
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "pipeline_stats": {
                "total_candidates": total,
                "average_score": round(sum(scores) / total, 4) if total else 0,
                "min_score": round(min(scores), 4) if scores else 0,
                "max_score": round(max(scores), 4) if scores else 0,
                "honeypot_count": honeypots,
            },
            "weights_applied": weights_applied or {},
            "recruiter_summary": recruiter_summary,
            "top_candidates": candidate_snapshots,
        }

"""Recruiter Intelligence: summary, explanation, and interview recommendation generators."""
from __future__ import annotations
import logging
from collections import Counter
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


class RecruiterIntelligence:
    """Generates recruiter-facing intelligence from ranking results."""

    # ------------------------------------------------------------------
    # 1. Recruiter Summary (batch-level)
    # ------------------------------------------------------------------

    def generate_summary(
        self,
        ranked_results: List[Dict[str, Any]],
        weights_applied: Optional[Dict[str, float]] = None,
    ) -> Dict[str, Any]:
        """Generate a high-level recruiter summary for the entire ranking run.

        Includes pipeline stats, talent distribution, key insights, and top picks.
        """
        total = len(ranked_results)
        if total == 0:
            return {"summary": "No candidates were evaluated.", "stats": {}}

        scores = [r["score"] for r in ranked_results]
        honeypots = [r for r in ranked_results if r.get("is_honeypot", False)]
        avg_score = sum(scores) / total
        top_5 = ranked_results[:5]

        # Location distribution
        locations = Counter()
        for r in ranked_results:
            ev = r.get("evaluation_details", {})
            loc = ev.get("sub_agents", {}).get("location", {}).get("candidate_location")
            locations[loc or "Unknown"] += 1

        # Experience distribution
        exp_buckets = {"0-3yr": 0, "3-5yr": 0, "5-10yr": 0, "10+yr": 0}
        for r in ranked_results:
            ev = r.get("evaluation_details", {})
            yoe = ev.get("sub_agents", {}).get("experience", {}).get("years_of_experience", 0)
            if yoe >= 10:
                exp_buckets["10+yr"] += 1
            elif yoe >= 5:
                exp_buckets["5-10yr"] += 1
            elif yoe >= 3:
                exp_buckets["3-5yr"] += 1
            else:
                exp_buckets["0-3yr"] += 1

        # Common skill gaps across pool
        all_missing = []
        for r in ranked_results:
            ev = r.get("evaluation_details", {})
            missing = ev.get("sub_agents", {}).get("technical", {}).get("missing_required", [])
            all_missing.extend(missing)
        gap_counts = Counter(all_missing).most_common(5)

        # Top-5 highlight
        top_highlights = []
        for r in top_5:
            expl = r.get("evaluation_details", {}).get("explainability", {})
            top_highlights.append({
                "candidate_id": r["candidate_id"],
                "rank": r["rank"],
                "score": r["score"],
                "key_strength": expl.get("strengths", ["N/A"])[0] if expl.get("strengths") else "N/A",
            })

        return {
            "total_candidates": total,
            "average_score": round(avg_score, 4),
            "score_range": {"min": round(min(scores), 4), "max": round(max(scores), 4)},
            "honeypot_count": len(honeypots),
            "top_5_candidates": top_highlights,
            "location_distribution": dict(locations.most_common(10)),
            "experience_distribution": exp_buckets,
            "common_skill_gaps": [{"skill": s, "count": c} for s, c in gap_counts],
            "weights_applied": weights_applied or {},
            "insights": self._generate_pool_insights(
                total, avg_score, len(honeypots), gap_counts, exp_buckets
            ),
        }

    def _generate_pool_insights(
        self, total, avg_score, honeypot_count, gap_counts, exp_buckets
    ) -> List[str]:
        insights = []
        if avg_score > 0.6:
            insights.append(
                f"Strong talent pool with average score of {round(avg_score * 100, 1)}%."
            )
        elif avg_score > 0.4:
            insights.append(
                f"Moderate talent pool (avg score {round(avg_score * 100, 1)}%). "
                "Consider broadening sourcing channels."
            )
        else:
            insights.append(
                f"Weak talent pool (avg score {round(avg_score * 100, 1)}%). "
                "JD requirements may need adjustment."
            )

        if honeypot_count > 0:
            pct = round(honeypot_count / total * 100, 1)
            insights.append(
                f"{honeypot_count} honeypot profiles detected ({pct}% of pool). "
                "Flagged and downranked automatically."
            )

        if gap_counts:
            top_gap = gap_counts[0][0]
            insights.append(
                f"Most common skill gap across candidates: {top_gap} "
                f"(missing from {gap_counts[0][1]} candidates)."
            )

        senior_count = exp_buckets.get("10+yr", 0) + exp_buckets.get("5-10yr", 0)
        if senior_count > total * 0.6:
            insights.append("Pool skews senior — strong for leadership roles.")
        elif senior_count < total * 0.3:
            insights.append("Pool skews junior — may need targeted senior sourcing.")

        return insights

    # ------------------------------------------------------------------
    # 2. Ranking Explanation (per-candidate)
    # ------------------------------------------------------------------

    def generate_explanation(
        self,
        eval_result: Dict[str, Any],
        rank: int,
        total: int,
        neighbor_above: Optional[Dict[str, Any]] = None,
        neighbor_below: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Generate verbose ranking explanation for a single candidate."""
        cand_id = eval_result["candidate_id"]
        score = eval_result["overall_score"]
        dims = eval_result.get("dimension_scores", {})
        explain = eval_result.get("explainability", {})

        # Score breakdown narrative
        breakdown_lines = []
        weights = eval_result.get("weights_applied", {})
        for dim, dim_score in sorted(dims.items(), key=lambda x: -x[1]):
            w = weights.get(dim, 0)
            contribution = round(dim_score * w * 100, 1)
            breakdown_lines.append(
                f"  {dim}: {round(dim_score * 100, 1)}% (weight {round(w * 100, 1)}%, contributes {contribution}pts)"
            )

        breakdown_text = "\n".join(breakdown_lines)

        # Position rationale
        position_text = f"Ranked #{rank} of {total} (score: {round(score * 100, 1)}%)."
        if neighbor_above:
            above_score = neighbor_above["overall_score"]
            gap = round((above_score - score) * 100, 1)
            position_text += (
                f" Trails #{rank - 1} ({neighbor_above['candidate_id']}) by {gap}pts."
            )
        if neighbor_below:
            below_score = neighbor_below["overall_score"]
            gap = round((score - below_score) * 100, 1)
            position_text += (
                f" Leads #{rank + 1} ({neighbor_below['candidate_id']}) by {gap}pts."
            )

        return {
            "candidate_id": cand_id,
            "rank": rank,
            "total_candidates": total,
            "overall_score": score,
            "position_rationale": position_text,
            "score_breakdown": breakdown_text,
            "strengths": explain.get("strengths", []),
            "gaps": explain.get("gaps", []),
            "risk_red_flags": explain.get("risk_red_flags", []),
            "recommendation_rationale": explain.get("recommendation_rationale", ""),
        }

    # ------------------------------------------------------------------
    # 3. Interview Recommendation (per-candidate)
    # ------------------------------------------------------------------

    def generate_interview_recommendation(
        self,
        eval_result: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Generate interview recommendation for a single candidate.

        Returns recommendation level, focus areas, risk probes, and culture-fit indicators.
        """
        score = eval_result["overall_score"]
        is_honeypot = eval_result.get("is_honeypot", False)
        dims = eval_result.get("dimension_scores", {})
        explain = eval_result.get("explainability", {})
        sub_agents = eval_result.get("sub_agents", {})

        # Recommendation level
        if is_honeypot:
            level = "NOT_RECOMMENDED"
            level_reason = "Flagged as synthetic/honeypot profile."
        elif score >= 0.70:
            level = "STRONGLY_RECOMMENDED"
            level_reason = "Excellent overall fit — prioritize for interviews."
        elif score >= 0.50:
            level = "RECOMMENDED"
            level_reason = "Solid candidate — proceed with standard interview process."
        elif score >= 0.35:
            level = "CONDITIONAL"
            level_reason = "Partial fit — interview only if pipeline is thin."
        else:
            level = "NOT_RECOMMENDED"
            level_reason = "Significant misalignment across multiple dimensions."

        # Suggested focus areas for interview
        focus_areas = []
        tech = sub_agents.get("technical", {})
        if tech.get("missing_required"):
            focus_areas.append(
                f"Verify proficiency in: {', '.join(tech['missing_required'][:3])}"
            )

        if dims.get("experience", 0) < 0.6:
            focus_areas.append(
                "Probe depth of experience — may be underexperienced for the level."
            )

        if dims.get("achievements", 0) > 0.7:
            focus_areas.append(
                "Ask for detailed case studies of quantified achievements."
            )

        if dims.get("semantic_similarity", 0) > 0.5:
            focus_areas.append(
                "Assess domain-specific knowledge alignment through system design questions."
            )

        if not focus_areas:
            focus_areas.append("Standard technical and behavioral interview recommended.")

        # Risk areas to probe
        risk_probes = []
        risk_data = sub_agents.get("risk", {})
        if risk_data.get("is_job_hopper"):
            risk_probes.append(
                "Frequent role changes — probe reasons for transitions and commitment expectations."
            )
        if risk_data.get("career_gaps"):
            risk_probes.append(
                "Career gaps detected — understand reasons and activities during gaps."
            )
        growth_data = sub_agents.get("growth", {})
        if growth_data.get("promotions_count", 0) == 0 and dims.get("experience", 0) > 0.5:
            risk_probes.append(
                "No title progression detected despite experience — explore career ambition."
            )

        # Culture-fit indicators from behavioral signals
        culture_fit = []
        behavioral = eval_result.get("behavioral_details", {})
        if behavioral.get("open_to_work"):
            culture_fit.append("Actively seeking — likely motivated and responsive.")
        rr = behavioral.get("recruiter_response_rate", 0) or 0
        if rr > 0.7:
            culture_fit.append(f"High recruiter engagement ({round(rr * 100)}% response rate).")
        elif rr < 0.3:
            culture_fit.append(
                f"Low recruiter engagement ({round(rr * 100)}% response rate) — may be passive."
            )
        github = behavioral.get("github_activity_score", 0) or 0
        if github > 70:
            culture_fit.append(f"Active open-source contributor (GitHub score: {github}/100).")

        avail = sub_agents.get("availability", {})
        notice = avail.get("notice_period_days", 30)
        if notice <= 15:
            culture_fit.append(f"Quick joiner — {notice}d notice period.")
        elif notice >= 60:
            culture_fit.append(f"Extended notice period ({notice}d) — plan timeline accordingly.")

        return {
            "candidate_id": eval_result["candidate_id"],
            "recommendation": level,
            "recommendation_reason": level_reason,
            "overall_score": score,
            "focus_areas": focus_areas,
            "risk_probes": risk_probes,
            "culture_fit_indicators": culture_fit,
            "is_honeypot": is_honeypot,
        }

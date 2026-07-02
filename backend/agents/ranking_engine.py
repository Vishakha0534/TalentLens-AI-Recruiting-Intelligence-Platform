"""Ranking Engine: full orchestration of multi-dimensional candidate scoring, sorting, and output.

Uses all 7 specialized agents + semantic similarity + role context + dynamic weights
to produce a comprehensive ranked candidate list with per-candidate explanations.
"""
from __future__ import annotations
import logging
from typing import Any, Dict, List, Optional

from backend.app.schemas.ingestion import Candidate, JobDescription
from backend.agents.role_decomposition import RoleDecompositionAgent
from backend.agents.meta_agent import MetaAgent, tokenize_and_clean, calculate_cosine
from backend.agents.technical_agent import TechnicalAgent
from backend.agents.experience_agent import ExperienceAgent
from backend.agents.achievement_agent import AchievementAgent
from backend.agents.growth_agent import GrowthAgent
from backend.agents.risk_agent import RiskAgent
from backend.agents.location_agent import LocationAgent
from backend.agents.availability_agent import AvailabilityAgent
from backend.agents.weight_engine import WeightEngine

logger = logging.getLogger(__name__)


class RankingEngine:
    """Engine coordinating multi-dimensional ranking of candidates against a job description.

    Scoring dimensions (10 total):
    1. technical_fit       — TechnicalAgent
    2. experience          — ExperienceAgent
    3. career_growth       — GrowthAgent
    4. achievements        — AchievementAgent
    5. behavior_signals    — Behavioral composite from RedRob signals
    6. risk                — RiskAgent (inverted: high risk = low score)
    7. location            — LocationAgent
    8. availability        — AvailabilityAgent
    9. semantic_similarity — Career narrative cosine similarity
    10. role_context       — Composite of seniority match + industry alignment
    """

    DIMENSIONS = [
        "technical_fit", "experience", "career_growth", "achievements",
        "behavior_signals", "risk", "location", "availability",
        "semantic_similarity", "role_context",
    ]

    def __init__(self, jd: JobDescription):
        self.jd = jd
        self.role_decomp = RoleDecompositionAgent(jd)
        self.meta_agent = MetaAgent(self.role_decomp)
        self.tech_agent = TechnicalAgent(self.role_decomp)
        self.exp_agent = ExperienceAgent(self.role_decomp)
        self.ach_agent = AchievementAgent(self.role_decomp)
        self.growth_agent = GrowthAgent(self.role_decomp)
        self.risk_agent = RiskAgent(self.role_decomp)
        self.location_agent = LocationAgent(self.role_decomp)
        self.availability_agent = AvailabilityAgent(self.role_decomp)
        self.weight_engine = WeightEngine(self.role_decomp)
        self._weights: Optional[Dict[str, float]] = None

    @property
    def weights(self) -> Dict[str, float]:
        if self._weights is None:
            self._weights = self.weight_engine.compute_weights()
        return self._weights

    # ------------------------------------------------------------------
    # Core scoring
    # ------------------------------------------------------------------

    def _compute_semantic_similarity(self, candidate: Candidate) -> float:
        """Compute career-narrative cosine similarity against JD text."""
        cand_narrative = self.meta_agent.build_candidate_narrative(candidate)
        jd_text = self.meta_agent.build_jd_text()
        tokens_cand = tokenize_and_clean(cand_narrative)
        tokens_jd = tokenize_and_clean(jd_text)
        return calculate_cosine(tokens_cand, tokens_jd)

    def _compute_role_context_score(self, candidate: Candidate, exp_res: Dict) -> float:
        """Compute role-context score from seniority alignment and industry match."""
        # Seniority component (from experience agent)
        seniority_match = 0.0
        detected = exp_res.get("detected_seniority_title", [])
        jd_targets = exp_res.get("jd_seniority_targets", [])
        if jd_targets and detected:
            if set(detected) & set(jd_targets):
                seniority_match = 1.0
            else:
                seniority_match = 0.3

        # Industry alignment component
        industry_match = 0.0
        jd_sections = self.role_decomp.jd.sections if self.role_decomp.jd else {}
        jd_text_lower = " ".join(jd_sections.values()).lower() if jd_sections else ""

        for entry in candidate.career_history[:2]:
            if entry.industry and entry.industry.lower() in jd_text_lower:
                industry_match = 1.0
                break
            # Partial match: check for common industry keywords
            if entry.industry:
                industry_lower = entry.industry.lower()
                ai_keywords = {"ai", "ml", "ai/ml", "machine learning", "data science"}
                tech_keywords = {"technology", "saas", "software"}
                if industry_lower in ai_keywords and any(k in jd_text_lower for k in ai_keywords):
                    industry_match = 0.8
                    break
                if industry_lower in tech_keywords and any(k in jd_text_lower for k in tech_keywords):
                    industry_match = 0.6
                    break

        return 0.6 * seniority_match + 0.4 * industry_match

    def _compute_behavior_signals_score(self, candidate: Candidate) -> float:
        """Compute raw behavioral engagement score from RedRob signals."""
        signals = candidate.redrob_signals
        github_val = (signals.github_activity_score or 0) / 100.0
        response = signals.recruiter_response_rate or 0.0
        open_to_work = 1.0 if signals.open_to_work_flag else 0.3

        return 0.40 * response + 0.35 * github_val + 0.25 * open_to_work

    def evaluate_candidate(self, candidate: Candidate) -> Dict[str, Any]:
        """Run all scoring agents and compute the unified evaluation for a single candidate."""
        # 1. Run all specialized agents
        tech_res = self.tech_agent.evaluate(candidate)
        exp_res = self.exp_agent.evaluate(candidate)
        ach_res = self.ach_agent.evaluate(candidate)
        growth_res = self.growth_agent.evaluate(candidate)
        risk_res = self.risk_agent.evaluate(candidate)
        loc_res = self.location_agent.evaluate(candidate)
        avail_res = self.availability_agent.evaluate(candidate)

        # 2. Compute additional dimensions
        semantic_sim = self._compute_semantic_similarity(candidate)
        role_context = self._compute_role_context_score(candidate, exp_res)
        behavior = self._compute_behavior_signals_score(candidate)

        # 3. Gather all dimension scores
        dimension_scores: Dict[str, float] = {
            "technical_fit": tech_res["score"],
            "experience": exp_res["score"],
            "career_growth": growth_res["score"],
            "achievements": ach_res["score"],
            "behavior_signals": round(behavior, 4),
            "risk": round(1.0 - risk_res["score"], 4),  # Invert: high risk → low score
            "location": loc_res["score"],
            "availability": avail_res["score"],
            "semantic_similarity": round(semantic_sim, 4),
            "role_context": round(role_context, 4),
        }

        # 4. Apply dynamic weights
        w = self.weights
        overall_score = sum(
            dimension_scores[dim] * w.get(dim, 0.0) for dim in self.DIMENSIONS
        )
        overall_score = max(0.0, min(1.0, overall_score))

        # 5. Honeypot penalty
        is_honeypot = risk_res.get("is_honeypot", False)
        if is_honeypot:
            overall_score = min(0.05, overall_score * 0.1)

        # 6. Confidence score based on data completeness
        confidence = self._compute_confidence(candidate)

        # 7. Generate explainability
        explain = self._generate_explainability(
            candidate, tech_res, exp_res, ach_res, growth_res, risk_res,
            loc_res, avail_res, is_honeypot, overall_score
        )

        return {
            "candidate_id": candidate.candidate_id,
            "overall_score": round(overall_score, 4),
            "confidence_score": round(confidence, 2),
            "is_honeypot": is_honeypot,
            "dimension_scores": dimension_scores,
            "weights_applied": w,
            "sub_agents": {
                "technical": tech_res,
                "experience": exp_res,
                "achievements": ach_res,
                "growth": growth_res,
                "risk": risk_res,
                "location": loc_res,
                "availability": avail_res,
            },
            "semantic_details": {
                "similarity_score": round(semantic_sim, 4),
            },
            "behavioral_details": {
                "composite_score": round(behavior, 4),
                "github_activity_score": candidate.redrob_signals.github_activity_score,
                "recruiter_response_rate": candidate.redrob_signals.recruiter_response_rate,
                "open_to_work": candidate.redrob_signals.open_to_work_flag,
            },
            "role_context_details": {
                "score": round(role_context, 4),
            },
            "explainability": explain,
        }

    def _compute_confidence(self, candidate: Candidate) -> float:
        """Data-completeness based confidence score."""
        score = 0.0
        if candidate.profile.location:
            score += 0.15
        if candidate.education:
            score += 0.15
        if candidate.skills:
            score += 0.20
        if candidate.profile.headline:
            score += 0.10
        has_descs = any(e.description for e in candidate.career_history)
        if has_descs:
            score += 0.25
        elif candidate.career_history:
            score += 0.10
        if candidate.redrob_signals.recruiter_response_rate is not None:
            score += 0.15
        return min(1.0, score)

    def _generate_explainability(
        self, candidate, tech_res, exp_res, ach_res, growth_res,
        risk_res, loc_res, avail_res, is_honeypot, overall_score
    ) -> Dict[str, Any]:
        """Generate structured explanation for the ranking decision."""
        strengths = []
        gaps = []
        red_flags = []

        # Strengths
        if tech_res["score"] > 0.7:
            strengths.append(
                f"Strong technical alignment: matched {len(tech_res['matched_required'])} required skills"
            )
        elif tech_res["matched_required"]:
            strengths.append(
                f"Matched required skills: {', '.join(tech_res['matched_required'])}"
            )

        if exp_res["years_of_experience"] >= exp_res["min_experience_required"] and exp_res["min_experience_required"] > 0:
            strengths.append(
                f"Meets experience threshold ({exp_res['years_of_experience']}yr vs {exp_res['min_experience_required']}yr required)"
            )

        if ach_res.get("quantified_metrics_count", 0) >= 2:
            strengths.append("Strong quantified achievements in career history")

        if growth_res.get("promotions_count", 0) > 0:
            strengths.append(
                f"Career progression: {growth_res['promotions_count']} title promotions detected"
            )

        if loc_res["score"] >= 0.85:
            strengths.append(f"Location match: {loc_res.get('reason', 'aligned')}")

        if avail_res["score"] >= 0.8:
            strengths.append(
                f"Highly available: {avail_res['notice_period_days']}d notice period"
            )

        if candidate.redrob_signals.open_to_work_flag:
            strengths.append("Actively open to new opportunities")

        # Gaps
        if tech_res.get("missing_required"):
            gaps.append(
                f"Missing required skills: {', '.join(tech_res['missing_required'])}"
            )

        if exp_res["years_of_experience"] < exp_res["min_experience_required"]:
            gaps.append(
                f"Under-experienced: {exp_res['years_of_experience']}yr vs {exp_res['min_experience_required']}yr required"
            )

        if loc_res["score"] < 0.5:
            gaps.append(f"Location mismatch: {loc_res.get('reason', '')}")

        if avail_res["score"] < 0.4:
            gaps.append(
                f"Low availability: {avail_res['notice_period_days']}d notice, limited engagement"
            )

        # Red Flags
        if is_honeypot:
            reasons = risk_res.get("honeypot_reasons", [])
            red_flags.append(
                f"Synthetic profile indicator (honeypot): {', '.join(reasons)}"
            )
        if risk_res.get("career_gaps"):
            for gap in risk_res["career_gaps"][:2]:
                red_flags.append(gap)
        if risk_res.get("is_job_hopper"):
            red_flags.append(
                f"Frequent short tenures: {len(risk_res.get('short_tenures', []))} roles under 6 months"
            )

        # Rationale
        if is_honeypot:
            rationale = "Flagged as synthetic/honeypot profile. Severely downranked."
        elif overall_score >= 0.75:
            rationale = (
                "Excellent fit: rich experience, strong technical alignment, "
                "progressive career, and good availability."
            )
        elif overall_score >= 0.50:
            rationale = (
                "Solid contender meeting core requirements with some secondary "
                "gaps in skills, location, or availability."
            )
        elif overall_score >= 0.30:
            rationale = (
                "Partial fit with notable gaps in technical alignment, "
                "experience, or significant risk indicators."
            )
        else:
            rationale = (
                "Low alignment across multiple dimensions. Significant gaps "
                "or risk indicators outweigh positive signals."
            )

        return {
            "strengths": strengths,
            "gaps": gaps,
            "risk_red_flags": red_flags,
            "recommendation_rationale": rationale,
        }

    # ------------------------------------------------------------------
    # Bulk ranking
    # ------------------------------------------------------------------

    def rank_candidates(
        self,
        candidates: List[Candidate],
        top_n: Optional[int] = None,
    ) -> List[Dict[str, Any]]:
        """Score, sort, and rank all candidates. Optionally limit to top_n.

        Returns list of ranked candidate dicts with full evaluation details.
        """
        evaluated = []
        for cand in candidates:
            eval_result = self.evaluate_candidate(cand)
            evaluated.append({
                "candidate": cand,
                "eval_result": eval_result,
                "score": eval_result["overall_score"],
                "candidate_id": cand.candidate_id,
            })

        # Sort: primary by score DESC, secondary by candidate_id ASC (tie-breaking)
        evaluated.sort(key=lambda x: (-x["score"], x["candidate_id"]))

        # Build ranked output
        ranked_results = []
        for index, item in enumerate(evaluated):
            cand = item["candidate"]
            eval_res = item["eval_result"]
            rank = index + 1

            explain = eval_res["explainability"]
            strength_str = "; ".join(explain["strengths"][:2])
            gap_str = "; ".join(explain["gaps"][:1])
            risk_str = "; ".join(explain["risk_red_flags"][:1])

            reasoning = f"Rank {rank}: {explain['recommendation_rationale']}"
            if strength_str:
                reasoning += f" Strengths: {strength_str}."
            if gap_str:
                reasoning += f" Gaps: {gap_str}."
            if risk_str:
                reasoning += f" Risks: {risk_str}."

            ranked_results.append({
                "candidate_id": cand.candidate_id,
                "rank": rank,
                "score": item["score"],
                "name": cand.profile.current_title or "Candidate",
                "is_honeypot": eval_res["is_honeypot"],
                "reasoning": reasoning,
                "evaluation_details": eval_res,
                "details": {
                    "strengths": explain["strengths"],
                    "gaps": explain["gaps"],
                    "risk_red_flags": explain["risk_red_flags"],
                    "recommendation_rationale": explain["recommendation_rationale"],
                    "dimension_scores": eval_res["dimension_scores"],
                    "weights_applied": eval_res["weights_applied"],
                    "sub_scores": {
                        "technical": eval_res["sub_agents"]["technical"]["score"],
                        "experience": eval_res["sub_agents"]["experience"]["score"],
                        "achievements": eval_res["sub_agents"]["achievements"]["score"],
                        "growth": eval_res["sub_agents"]["growth"]["score"],
                        "risk": eval_res["sub_agents"]["risk"]["score"],
                        "location": eval_res["sub_agents"]["location"]["score"],
                        "availability": eval_res["sub_agents"]["availability"]["score"],
                    },
                    "behavioral_details": eval_res["behavioral_details"],
                    "semantic_details": eval_res["semantic_details"],
                },
            })

        logger.info("Successfully ranked %d candidates", len(ranked_results))

        if top_n is not None:
            return ranked_results[:top_n]
        return ranked_results

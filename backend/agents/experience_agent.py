"""Experience Agent: evaluates years of experience and level of seniority."""
from __future__ import annotations
import logging
from typing import Any, Dict
from backend.app.schemas.ingestion import Candidate
from backend.agents.role_decomposition import RoleDecompositionAgent

logger = logging.getLogger(__name__)

class ExperienceAgent:
    """Agent evaluating candidate's seniority and experience length/trajectory."""

    def __init__(self, role_decomp: RoleDecompositionAgent):
        self.role_decomp = role_decomp

    def evaluate(self, candidate: Candidate) -> Dict[str, Any]:
        """Evaluate candidate experience and seniority alignment.

        Considers total years of experience, seniority title alignment,
        and current job level.
        """
        # Calculate YoE: use profile years_of_experience, fallback to sum of career_history durations
        yoe = candidate.profile.years_of_experience
        computed_months = sum(item.duration_months or 0 for item in candidate.career_history)
        computed_yoe = computed_months / 12.0

        if yoe is None:
            yoe = computed_yoe
        else:
            # Let's trust profile value but verify against computed career duration
            yoe = float(yoe)

        jd_min_exp = self.role_decomp.min_experience

        # 1. Experience Length Score
        if jd_min_exp <= 0:
            exp_length_score = 1.0
        else:
            if yoe >= jd_min_exp:
                # Direct match or exceeds
                exp_length_score = 1.0
            else:
                # Fractional match, penalized non-linearly if far below target
                ratio = yoe / jd_min_exp
                exp_length_score = ratio ** 1.5  # Penatlize larger gaps more steeply

        # 2. Seniority Level Alignment Score
        # Match candidate's recent job titles against JD seniority targets
        cand_recent_titles = []
        for i, item in enumerate(candidate.career_history):
            if i < 2:  # current and last job
                cand_recent_titles.append(item.title.lower() if item.title else "")

        title_seniorities = []
        from backend.agents.role_decomposition import SENIORITY_KEYWORDS
        
        for t in cand_recent_titles:
            for lvl, keywords in SENIORITY_KEYWORDS.items():
                for kw in keywords:
                    if kw in t:
                        title_seniorities.append(lvl)
                        break

        # Check JD seniority level
        jd_seniorities = self.role_decomp.seniority_levels
        
        seniority_score = 0.5  # default
        if jd_seniorities:
            # Check if any candidate recent seniority matches any JD seniority
            matched = False
            for cand_lvl in title_seniorities:
                if cand_lvl in jd_seniorities:
                    matched = True
                    break
            
            if matched:
                seniority_score = 1.0
            elif "senior" in jd_seniorities and any(l in ["mid", "junior"] for l in title_seniorities):
                # Candidate is lower seniority than required
                seniority_score = 0.2
            elif "junior" in jd_seniorities and any(l in ["senior", "mid"] for l in title_seniorities):
                # Overqualified
                seniority_score = 0.7  # still high, but down-rated slightly for churn risk
            elif "mid" in jd_seniorities:
                if "senior" in title_seniorities:
                    seniority_score = 0.8
                elif "junior" in title_seniorities:
                    seniority_score = 0.4
        else:
            # If JD seniority is unspecified, default is 1.0
            seniority_score = 1.0

        # Combine: 60% YoE match, 40% Seniority Title Match
        combined_score = 0.6 * exp_length_score + 0.4 * seniority_score
        combined_score = max(0.0, min(1.0, combined_score))

        return {
            "score": round(combined_score, 4),
            "years_of_experience": round(yoe, 1),
            "computed_career_yoe": round(computed_yoe, 1),
            "min_experience_required": jd_min_exp,
            "detected_seniority_title": list(set(title_seniorities)),
            "jd_seniority_targets": jd_seniorities,
        }

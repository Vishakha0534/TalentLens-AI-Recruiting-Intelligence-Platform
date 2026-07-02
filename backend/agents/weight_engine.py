"""Dynamic Weight Engine: computes context-sensitive scoring weights from JD analysis."""
from __future__ import annotations
import logging
from typing import Any, Dict

from backend.agents.role_decomposition import RoleDecompositionAgent

logger = logging.getLogger(__name__)

# Default baseline weights (sum to 1.0)
DEFAULT_WEIGHTS: Dict[str, float] = {
    "technical_fit": 0.20,
    "experience": 0.15,
    "career_growth": 0.08,
    "achievements": 0.10,
    "behavior_signals": 0.07,
    "risk": 0.10,
    "location": 0.05,
    "availability": 0.10,
    "semantic_similarity": 0.10,
    "role_context": 0.05,
}


class WeightEngine:
    """Computes dynamic, role-context-aware weights for each scoring dimension.

    The engine adjusts baseline weights based on JD characteristics:
    - Heavy technical requirements → boost technical_fit
    - Strict experience threshold → boost experience
    - Location-specific role → boost location
    - Urgency (notice preference) → boost availability
    """

    def __init__(self, role_decomp: RoleDecompositionAgent):
        self.role_decomp = role_decomp

    def compute_weights(self) -> Dict[str, float]:
        """Compute normalized dynamic weights based on JD context.

        Returns a dict with keys matching scoring dimensions,
        values summing to 1.0.
        """
        weights = dict(DEFAULT_WEIGHTS)

        # 1. Technical depth signal: lots of required skills → boost technical
        num_required = len(self.role_decomp.required_skills)
        num_preferred = len(self.role_decomp.preferred_skills)
        total_skills = num_required + num_preferred

        if total_skills >= 8:
            weights["technical_fit"] += 0.06
            weights["semantic_similarity"] += 0.02
        elif total_skills >= 4:
            weights["technical_fit"] += 0.03

        # 2. Experience strictness: high min_experience → boost experience weight
        min_exp = self.role_decomp.min_experience
        if min_exp >= 8:
            weights["experience"] += 0.05
            weights["career_growth"] += 0.02
        elif min_exp >= 5:
            weights["experience"] += 0.03

        # 3. Location importance: if JD specifies location → boost location
        if self.role_decomp.preferred_locations:
            weights["location"] += 0.04

        # 4. Seniority signal: senior roles emphasize growth and risk more
        seniority = self.role_decomp.seniority_levels
        if "senior" in seniority:
            weights["career_growth"] += 0.02
            weights["achievements"] += 0.02
            weights["risk"] += 0.01
        elif "junior" in seniority:
            weights["technical_fit"] += 0.02
            weights["availability"] += 0.02

        # 5. Urgency: if notice period preference is immediate, boost availability
        if self.role_decomp.jd and self.role_decomp.jd.sections:
            for _, content in self.role_decomp.jd.sections.items():
                if "immediate" in content.lower():
                    weights["availability"] += 0.04
                    break

        # Normalize to sum to 1.0
        total = sum(weights.values())
        if total > 0:
            weights = {k: round(v / total, 4) for k, v in weights.items()}

        logger.info("Dynamic weights computed: %s", weights)
        return weights

    def get_weight_explanation(self) -> Dict[str, Any]:
        """Return weights with human-readable justification."""
        weights = self.compute_weights()
        factors = []

        num_skills = len(self.role_decomp.required_skills) + len(
            self.role_decomp.preferred_skills
        )
        if num_skills >= 8:
            factors.append(
                f"Heavy technical requirements ({num_skills} skills listed) → boosted technical_fit"
            )
        if self.role_decomp.min_experience >= 5:
            factors.append(
                f"Strict experience threshold ({self.role_decomp.min_experience}+ years) → boosted experience"
            )
        if self.role_decomp.preferred_locations:
            factors.append(
                f"Location-specific role ({', '.join(self.role_decomp.preferred_locations)}) → boosted location"
            )
        if "senior" in self.role_decomp.seniority_levels:
            factors.append(
                "Senior-level role → boosted career_growth, achievements, risk"
            )

        return {
            "weights": weights,
            "adjustment_factors": factors,
            "baseline_weights": dict(DEFAULT_WEIGHTS),
        }

"""Growth Agent: evaluates candidate's career trajectory, promotions, and tenure velocity."""
from __future__ import annotations
import logging
from typing import Any, Dict, List
from backend.app.schemas.ingestion import Candidate
from backend.agents.role_decomposition import RoleDecompositionAgent

logger = logging.getLogger(__name__)

# Map title categories to numerical seniority tiers to compute advancement
def get_title_tier(title: str) -> int:
    title_lower = title.lower()
    if any(k in title_lower for k in ["intern", "junior", "jr", "associate", "entry"]):
        return 1
    if any(k in title_lower for k in ["architect", "principal", "director", "manager", "head", "vp", "cto"]):
        return 4
    if any(k in title_lower for k in ["senior", "sr", "staff", "lead"]):
        return 3
    if any(k in title_lower for k in ["engineer", "developer", "scientist", "analyst", "researcher"]):
        return 2
    return 1

class GrowthAgent:
    """Agent evaluating career velocity, promotions, and organizational stability."""

    def __init__(self, role_decomp: RoleDecompositionAgent):
        self.role_decomp = role_decomp

    def evaluate(self, candidate: Candidate) -> Dict[str, Any]:
        """Evaluate carrier trajectory, title progression (promotions), and role duration."""
        history = candidate.career_history
        if not history:
            return {
                "score": 0.5,
                "reason": "No career history to evaluate growth",
                "promotions": 0,
                "avg_tenure_months": 0,
            }

        # 1. Analyze Promotions / Title Upgrades
        # history is ordered reverse-chronologically (recent first)
        tiers = [get_title_tier(item.title or "Unknown") for item in history]
        
        promotions = 0
        # Check from past to present (right to left in the tiers list)
        for i in range(len(tiers) - 1, 0, -1):
            if tiers[i-1] > tiers[i]:
                promotions += 1

        # 2. Analyze Tenure Stability
        total_months = sum(item.duration_months or 0 for item in history)
        avg_tenure = total_months / len(history) if history else 0

        # Compute growth score
        # Base rating starting at 0.5
        score = 0.5

        # Promotion bonus (up to 0.3)
        if promotions > 0:
            score += min(0.3, promotions * 0.15)
        
        # Consistent progression bonus
        # If current tier is 3 or 4 and start tier was lower
        if len(tiers) >= 2 and tiers[0] > tiers[-1]:
            score += 0.1
        
        # Tenure stability rating:
        # Penalize if average tenure is very short (< 8 months)
        # Reward if average tenure is healthy (18 to 36 months)
        if avg_tenure >= 18:
            score += 0.1
        elif avg_tenure < 8:
            score -= 0.15

        # Cap score between 0.0 and 1.0
        score = max(0.0, min(1.0, score))

        return {
            "score": round(score, 4),
            "promotions_count": promotions,
            "title_tiers": tiers,
            "avg_tenure_months": round(avg_tenure, 1),
            "total_career_months": total_months,
        }

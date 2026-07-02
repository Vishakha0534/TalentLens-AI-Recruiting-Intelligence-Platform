"""Achievement Agent: evaluates projects, scope, and impact metrics."""
from __future__ import annotations
import logging
import re
from typing import Any, Dict
from backend.app.schemas.ingestion import Candidate
from backend.agents.role_decomposition import RoleDecompositionAgent

logger = logging.getLogger(__name__)

# List of typical action verbs representing leadership or technical ownership
ACTION_VERBS = {
    "led", "architected", "optimized", "scaled", "designed", "built",
    "developed", "implemented", "launched", "managed", "created",
    "improved", "increased", "reduced", "spearheaded", "accelerated",
    "engineered", "delivered", "overhauled", "refactored", "migrated",
}

# Regex to detect numeric or percentage metrics that imply quantified impact
METRIC_PATTERNS = [
    re.compile(r"\b\d+%\b"),                      # e.g., 30%
    re.compile(r"\$\d+(?:\.\d+)?(?:k|m|b)?\b", re.IGNORECASE),  # e.g., $10k, $4.5M
    re.compile(r"\b\d+\s*(?:k|m|b|\+)\s*(?:users|reqs?|requests|queries|events|users|customers|downloads|servers|nodes|containers)\b", re.IGNORECASE), # e.g., 100k requests, 10m users
    re.compile(r"\b\d+\s*(?:gb|tb|pb|tb/s|million|billion|million+)\b", re.IGNORECASE), # e.g., 50 TB, 2 million
    re.compile(r"\b(?:99\.\d+|100)%\s*(?:sla|availability|uptime)\b", re.IGNORECASE), # e.g., 99.9% uptime
    re.compile(r"\b(?:from|to)\s+\d+(?:k|m|b)?\b", re.IGNORECASE), # scale from X to Y
]

class AchievementAgent:
    """Agent evaluating candidate achievements, impact, and project scope."""

    def __init__(self, role_decomp: RoleDecompositionAgent):
        self.role_decomp = role_decomp

    def evaluate(self, candidate: Candidate) -> Dict[str, Any]:
        """Evaluate achievements of a candidate by inspecting career history descriptions.

        Looks for action verbs and quantified impact metrics.
        """
        history = candidate.career_history
        if not history:
            return {
                "score": 0.5,
                "reason": "No career history provided to analyze metrics",
                "action_verbs_count": 0,
                "quantified_metrics_count": 0,
                "achievement_highlights": [],
            }

        total_entries = len(history)
        entries_scores = []
        action_verbs_found = []
        metrics_found = []
        highlights = []

        for index, entry in enumerate(history):
            desc = entry.description or ""
            if not desc:
                # Fallback for empty descriptions
                entries_scores.append(0.4 if entry.title != "Unknown" else 0.2)
                continue

            words = [w.strip(".,;:?!()\"'").lower() for w in desc.split()]
            
            # 1. Count action verbs
            verbs = [w for w in words if w in ACTION_VERBS]
            action_verbs_found.extend(verbs)

            # 2. Count metric patterns matched
            entry_metrics = []
            for pattern in METRIC_PATTERNS:
                matches = pattern.findall(desc)
                if matches:
                    entry_metrics.extend(matches)
            metrics_found.extend(entry_metrics)

            # Base score for writing a detailed description
            entry_score = 0.5
            
            # Add points for verb verbs
            entry_score += min(0.2, len(set(verbs)) * 0.05)
            
            # Add points for quantified metrics
            entry_score += min(0.3, len(entry_metrics) * 0.10)

            # Give a recency weight (more weight to current/recent roles)
            weight = 1.0 if index == 0 else (0.8 if index == 1 else 0.5)
            entries_scores.append(entry_score * weight)

            if len(verbs) > 0 or len(entry_metrics) > 0:
                highlights.append(
                    f"Role '{entry.title}' at {entry.company}: contains "
                    f"{len(set(verbs))} action verbs and {len(entry_metrics)} metrics."
                )

        # Average candidate achievements score
        if entries_scores:
            avg_score = sum(entries_scores) / len(entries_scores)
        else:
            avg_score = 0.5

        # Normalize score between 0.0 and 1.0
        final_score = max(0.0, min(1.0, avg_score))

        return {
            "score": round(final_score, 4),
            "action_verbs_count": len(action_verbs_found),
            "quantified_metrics_count": len(metrics_found),
            "detected_verbs": list(set(action_verbs_found))[:10],
            "detected_metrics": list(set(metrics_found))[:10],
            "achievement_highlights": highlights,
        }

"""Availability Agent: evaluates candidate readiness based on notice period, engagement signals."""
from __future__ import annotations
import logging
from typing import Any, Dict

from backend.app.schemas.ingestion import Candidate
from backend.agents.role_decomposition import RoleDecompositionAgent

logger = logging.getLogger(__name__)

# Default JD notice preference (immediate to 30 days)
DEFAULT_MAX_NOTICE_DAYS = 30
MAX_NOTICE_DAYS = 90


class AvailabilityAgent:
    """Agent evaluating candidate's readiness and availability for hire."""

    def __init__(self, role_decomp: RoleDecompositionAgent):
        self.role_decomp = role_decomp
        # Extract notice preference from JD sections if available
        self.max_preferred_notice = self._extract_notice_preference()

    def _extract_notice_preference(self) -> int:
        """Parse JD sections for notice period preference."""
        if not self.role_decomp.jd or not self.role_decomp.jd.sections:
            return DEFAULT_MAX_NOTICE_DAYS

        for section_name, content in self.role_decomp.jd.sections.items():
            content_lower = content.lower()
            if "immediate" in content_lower and "30 days" in content_lower:
                return 30
            if "immediate" in content_lower and "15 days" in content_lower:
                return 15
            if "immediate" in content_lower:
                return 0
        return DEFAULT_MAX_NOTICE_DAYS

    def evaluate(self, candidate: Candidate) -> Dict[str, Any]:
        """Score candidate availability based on notice period, open-to-work, and recruiter response.

        Components (weighted within this dimension):
        - Notice period alignment: 50% weight
        - Open to work flag: 25% weight
        - Recruiter response rate: 25% weight
        """
        signals = candidate.redrob_signals

        # 1. Notice Period Score
        notice = signals.notice_period_days
        if notice is None:
            notice = 30  # default assumption
            notice_score = 0.5  # uncertain
        elif notice <= self.max_preferred_notice:
            notice_score = 1.0
        else:
            # Linear decay from 1.0 at max_preferred to 0.0 at MAX_NOTICE_DAYS
            remaining_range = MAX_NOTICE_DAYS - self.max_preferred_notice
            if remaining_range <= 0:
                notice_score = 0.0
            else:
                overshoot = notice - self.max_preferred_notice
                notice_score = max(0.0, 1.0 - (overshoot / remaining_range))

        # 2. Open to Work Score
        open_to_work = signals.open_to_work_flag
        if open_to_work is None:
            otw_score = 0.5
        else:
            otw_score = 1.0 if open_to_work else 0.3

        # 3. Recruiter Response Rate Score
        response_rate = signals.recruiter_response_rate
        if response_rate is None:
            rr_score = 0.5
        else:
            rr_score = min(1.0, response_rate)

        # Weighted combination
        score = 0.50 * notice_score + 0.25 * otw_score + 0.25 * rr_score
        score = max(0.0, min(1.0, score))

        return {
            "score": round(score, 4),
            "notice_period_days": notice,
            "notice_score": round(notice_score, 4),
            "open_to_work": bool(open_to_work) if open_to_work is not None else None,
            "open_to_work_score": round(otw_score, 4),
            "recruiter_response_rate": response_rate,
            "recruiter_response_score": round(rr_score, 4),
            "max_preferred_notice": self.max_preferred_notice,
        }

"""Risk Agent: identifies anomalies, gaps, job-hopping, and honeypot flags."""
from __future__ import annotations
import logging
from datetime import datetime
from typing import Any, Dict, List
from backend.app.schemas.ingestion import Candidate
from backend.agents.role_decomposition import RoleDecompositionAgent

logger = logging.getLogger(__name__)

def parse_date(date_str: str | None) -> datetime | None:
    if not date_str:
        return None
    try:
        # Expected format YYYY-MM-DD
        return datetime.strptime(date_str.strip(), "%Y-%m-%d")
    except ValueError:
        try:
            # Fallback format YYYY-MM
            return datetime.strptime(date_str.strip(), "%Y-%m")
        except ValueError:
            return None

class RiskAgent:
    """Agent that assesses profile risks such as career gaps, job-hopping, and honeypots."""

    def __init__(self, role_decomp: RoleDecompositionAgent):
        self.role_decomp = role_decomp

    def evaluate(self, candidate: Candidate) -> Dict[str, Any]:
        """Evaluate profile risks and flag.

        Returns details containing score, is_honeypot, gaps, and job-shopping flags.
        """
        is_honeypot = candidate.quality.is_honeypot
        honeypot_reasons = list(candidate.quality.honeypot_reasons or [])

        # 1. Analyze Job Hopping
        # Criteria: multiple roles with duration_months < 6 (excluding current role)
        short_roles = []
        for entry in candidate.career_history:
            if not entry.is_current:
                dur = entry.duration_months
                if dur is not None and dur < 6:
                    short_roles.append(f"{entry.title} at {entry.company} ({dur} months)")

        is_job_hopper = len(short_roles) >= 2

        # 2. Analyze Career Gaps (> 6 months / 183 days)
        career_gaps = []
        history = candidate.career_history

        # Parse start and end dates
        parsed_entries = []
        for e in history:
            s_date = parse_date(e.start_date)
            e_date = parse_date(e.end_date)
            # If current job and end_date is null, use current date
            if e.is_current and not e_date:
                e_date = datetime.now()
            if s_date:
                parsed_entries.append((s_date, e_date, e.title, e.company))

        # Sort from oldest to newest start date
        parsed_entries.sort(key=lambda x: x[0])

        for i in range(len(parsed_entries) - 1):
            curr_end = parsed_entries[i][1]
            next_start = parsed_entries[i+1][0]
            
            if curr_end and next_start and next_start > curr_end:
                gap_days = (next_start - curr_end).days
                if gap_days > 183:  # approx 6 months
                    gap_months = round(gap_days / 30.4, 1)
                    career_gaps.append(
                        f"Gap of {gap_months} months between '{parsed_entries[i][2]} at {parsed_entries[i][3]}' "
                        f"and '{parsed_entries[i+1][2]} at {parsed_entries[i+1][3]}'"
                    )

        # 3. Calculate Risk Score [0.0, 1.0]
        # High risk score indicates high concern
        risk_score = 0.0

        if is_honeypot:
            risk_score = 1.0
        else:
            if is_job_hopper:
                risk_score += 0.35
            if career_gaps:
                risk_score += min(0.35, len(career_gaps) * 0.15)
            
            # Additional check: no career history
            if not history:
                risk_score += 0.5

        risk_score = max(0.0, min(1.0, risk_score))

        return {
            "score": round(risk_score, 4),
            "is_honeypot": is_honeypot,
            "honeypot_reasons": honeypot_reasons,
            "is_job_hopper": is_job_hopper,
            "short_tenures": short_roles,
            "career_gaps": career_gaps,
        }

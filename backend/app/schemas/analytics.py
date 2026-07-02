"""Analytics schemas."""
from __future__ import annotations

from typing import Any, Dict, List

from pydantic import BaseModel


class AnalyticsOverview(BaseModel):
    """High-level platform analytics."""
    total_candidates: int = 0
    total_datasets: int = 0
    total_rankings: int = 0
    total_evaluations: int = 0
    total_submissions: int = 0
    active_candidates: int = 0
    completed_rankings: int = 0


class SkillDistribution(BaseModel):
    """Distribution of skills across candidates."""
    skills: Dict[str, int] = {}  # skill_name → count
    total_candidates: int = 0


class ExperienceDistribution(BaseModel):
    """Distribution of experience levels."""
    ranges: Dict[str, int] = {}  # range_label → count
    average_years: float = 0.0
    total_candidates: int = 0


class PipelineAnalytics(BaseModel):
    """Recruiting pipeline analytics."""
    stages: Dict[str, int] = {}  # stage → count
    conversion_rates: Dict[str, float] = {}
    recent_activity: List[Dict[str, Any]] = []

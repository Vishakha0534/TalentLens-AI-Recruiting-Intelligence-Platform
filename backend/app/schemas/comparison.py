"""Comparison schemas."""
from __future__ import annotations

from typing import Any, Dict, List

from pydantic import BaseModel, Field


class ComparisonRequest(BaseModel):
    """Request to compare candidates."""
    candidate_ids: List[int] = Field(..., min_length=2, max_length=10)
    criteria: List[str] = Field(
        default_factory=lambda: ["skills", "experience", "education", "location"]
    )


class ComparisonDetail(BaseModel):
    """Comparison detail for a single candidate."""
    candidate_id: int
    name: str
    scores: Dict[str, Any] = {}
    strengths: List[str] = []
    weaknesses: List[str] = []


class ComparisonResponse(BaseModel):
    """Full comparison result."""
    candidate_ids: List[int]
    criteria: List[str]
    candidates: List[ComparisonDetail]
    recommendation: str = ""

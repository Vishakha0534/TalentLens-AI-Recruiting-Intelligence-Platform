"""Ranking schemas."""
from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class RankingCreate(BaseModel):
    """Schema for creating a ranking job."""
    name: str = Field(..., min_length=1, max_length=255)
    dataset_id: Optional[int] = None
    criteria: Dict[str, Any] = Field(
        default_factory=lambda: {
            "skill_weight": 0.4,
            "experience_weight": 0.3,
            "education_weight": 0.2,
            "location_weight": 0.1,
        }
    )


class RankingResponse(BaseModel):
    """Full ranking response."""
    id: int
    name: str
    dataset_id: Optional[int] = None
    criteria: Dict[str, Any] = Field(default_factory=dict)
    status: str = "pending"
    total_candidates: int = 0
    created_by: Optional[int] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class RankingResultResponse(BaseModel):
    """Individual ranking result for a candidate."""
    id: int
    ranking_id: int
    candidate_id: int
    score: float
    rank: Optional[int] = None
    details: Dict[str, Any] = Field(default_factory=dict)
    created_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class RankingListResponse(BaseModel):
    """Paginated ranking list."""
    total: int
    page: int
    page_size: int
    rankings: List[RankingResponse]


class RankingResultListResponse(BaseModel):
    """Paginated ranking results."""
    total: int
    results: List[RankingResultResponse]

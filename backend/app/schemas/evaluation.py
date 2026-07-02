"""Evaluation schemas."""
from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


class EvaluationCreate(BaseModel):
    """Schema for creating an evaluation."""
    candidate_id: int
    criteria: Optional[str] = Field(None, max_length=255)
    score: float = Field(..., ge=0.0, le=10.0)
    notes: Optional[str] = None


class EvaluationUpdate(BaseModel):
    """Schema for updating an evaluation."""
    criteria: Optional[str] = None
    score: Optional[float] = Field(None, ge=0.0, le=10.0)
    notes: Optional[str] = None


class EvaluationResponse(BaseModel):
    """Full evaluation response."""
    id: int
    candidate_id: int
    evaluator_id: int
    criteria: Optional[str] = None
    score: float
    notes: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class EvaluationListResponse(BaseModel):
    """Paginated evaluation list."""
    total: int
    page: int
    page_size: int
    evaluations: List[EvaluationResponse]

"""Submission schemas."""
from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class SubmissionCreate(BaseModel):
    """Schema for creating a submission."""
    dataset_id: Optional[int] = None
    ranking_id: Optional[int] = None
    result_data: Dict[str, Any] = Field(default_factory=dict)
    notes: Optional[str] = None


class SubmissionResponse(BaseModel):
    """Full submission response."""
    id: int
    dataset_id: Optional[int] = None
    ranking_id: Optional[int] = None
    submitted_by: int
    status: str = "submitted"
    result_data: Dict[str, Any] = {}
    notes: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class SubmissionListResponse(BaseModel):
    """Paginated submission list."""
    total: int
    page: int
    page_size: int
    submissions: List[SubmissionResponse]

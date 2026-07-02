"""Dataset schemas."""
from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


class DatasetCreate(BaseModel):
    """Schema for creating a dataset."""
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    source: Optional[str] = Field(None, max_length=100)
    file_path: Optional[str] = None


class DatasetUpdate(BaseModel):
    """Schema for updating a dataset."""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    source: Optional[str] = None
    status: Optional[str] = Field(None, pattern="^(active|processing|archived)$")


class DatasetResponse(BaseModel):
    """Full dataset response."""
    id: int
    name: str
    description: Optional[str] = None
    source: Optional[str] = None
    file_path: Optional[str] = None
    candidate_count: int = 0
    status: str = "active"
    created_by: Optional[int] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class DatasetListResponse(BaseModel):
    """Paginated dataset list."""
    total: int
    page: int
    page_size: int
    datasets: List[DatasetResponse]

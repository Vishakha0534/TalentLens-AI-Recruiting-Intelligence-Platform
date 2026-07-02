"""Export schemas."""
from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class ExportRequest(BaseModel):
    """Schema for requesting a data export."""
    export_type: str = Field(default="csv", pattern="^(csv|json|xlsx)$")
    filters: Dict[str, Any] = Field(default_factory=dict)


class ExportResponse(BaseModel):
    """Export job response."""
    id: int
    export_type: str
    status: str
    file_path: Optional[str] = None
    filters: Dict[str, Any] = {}
    record_count: int = 0
    error_message: Optional[str] = None
    created_by: Optional[int] = None
    created_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class ExportListResponse(BaseModel):
    """Paginated export job list."""
    total: int
    page: int
    page_size: int
    exports: List[ExportResponse]

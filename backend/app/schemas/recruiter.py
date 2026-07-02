"""Recruiter schemas."""
from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel


class RecruiterProfile(BaseModel):
    """Recruiter profile (extends User)."""
    id: int
    email: str
    full_name: str
    role: str
    is_active: bool
    created_at: Optional[datetime] = None
    total_evaluations: int = 0
    total_submissions: int = 0

    model_config = {"from_attributes": True}


class RecruiterUpdate(BaseModel):
    """Schema for updating recruiter profile."""
    full_name: Optional[str] = None


class RecruiterDashboard(BaseModel):
    """Recruiter dashboard summary."""
    profile: RecruiterProfile
    recent_evaluations: List[Dict[str, Any]] = []
    recent_submissions: List[Dict[str, Any]] = []
    active_rankings: int = 0
    pending_exports: int = 0

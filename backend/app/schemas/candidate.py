"""Candidate CRUD schemas."""
from __future__ import annotations

from datetime import datetime
from typing import Any, List, Optional

from pydantic import BaseModel, EmailStr, Field


class CandidateCreate(BaseModel):
    """Schema for creating a candidate."""
    name: str = Field(..., min_length=1, max_length=255)
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(None, max_length=50)
    location: Optional[str] = Field(None, max_length=255)
    country: Optional[str] = Field(None, max_length=100)
    headline: Optional[str] = Field(None, max_length=500)
    years_experience: Optional[float] = Field(None, ge=0)
    skills: List[str] = Field(default_factory=list)
    education: List[dict[str, Any]] = Field(default_factory=list)
    career_history: List[dict[str, Any]] = Field(default_factory=list)
    resume_url: Optional[str] = None
    source: Optional[str] = Field(None, max_length=100)
    notes: Optional[str] = None


class CandidateUpdate(BaseModel):
    """Schema for updating a candidate."""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    location: Optional[str] = None
    country: Optional[str] = None
    headline: Optional[str] = None
    years_experience: Optional[float] = Field(None, ge=0)
    skills: Optional[List[str]] = None
    education: Optional[List[dict[str, Any]]] = None
    career_history: Optional[List[dict[str, Any]]] = None
    resume_url: Optional[str] = None
    source: Optional[str] = None
    status: Optional[str] = Field(None, pattern="^(active|archived|rejected)$")
    notes: Optional[str] = None


class CandidateResponse(BaseModel):
    """Full candidate response."""
    id: int
    name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    location: Optional[str] = None
    country: Optional[str] = None
    headline: Optional[str] = None
    years_experience: Optional[float] = None
    skills: List[str] = Field(default_factory=list)
    education: List[dict[str, Any]] = Field(default_factory=list)
    career_history: List[dict[str, Any]] = Field(default_factory=list)
    resume_url: Optional[str] = None
    source: Optional[str] = None
    status: str = "active"
    notes: Optional[str] = None
    created_by: Optional[int] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class CandidateListResponse(BaseModel):
    """Paginated candidate list."""
    total: int
    page: int
    page_size: int
    candidates: List[CandidateResponse]


class CandidateFilter(BaseModel):
    """Candidate search/filter parameters."""
    name: Optional[str] = None
    location: Optional[str] = None
    min_experience: Optional[float] = None
    max_experience: Optional[float] = None
    skills: Optional[List[str]] = None
    status: Optional[str] = None

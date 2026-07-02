"""Pydantic v2 schemas for the TalentLens data ingestion layer."""
from __future__ import annotations
from pydantic import BaseModel, Field
from typing import Optional


class CareerEntry(BaseModel):
    """A single career history entry."""
    title: str
    company: str
    description: Optional[str] = None
    duration_months: Optional[int] = None
    is_current: bool = False
    industry: Optional[str] = None
    company_size: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None


class Education(BaseModel):
    """A single education entry."""
    degree: Optional[str] = None
    field_of_study: Optional[str] = None
    institution: Optional[str] = None
    graduation_year: Optional[int] = None
    gpa: Optional[float] = None


class RedrobSignals(BaseModel):
    """Behavioral signals from the Redrob platform."""
    recruiter_response_rate: Optional[float] = None
    open_to_work_flag: Optional[bool] = None
    notice_period_days: Optional[int] = None
    github_activity_score: Optional[int] = None
    willing_to_relocate: Optional[bool] = None


class CandidateProfile(BaseModel):
    """Top-level profile metadata for a candidate."""
    current_title: str = "Unknown"
    years_of_experience: Optional[float] = None
    location: Optional[str] = None
    country: Optional[str] = None
    headline: Optional[str] = None


class QualityMetadata(BaseModel):
    """Data quality annotations added during ingestion."""
    is_honeypot: bool = False
    honeypot_reasons: list[str] = Field(default_factory=list)
    missing_fields: list[str] = Field(default_factory=list)
    normalization_applied: list[str] = Field(default_factory=list)


class Candidate(BaseModel):
    """A fully hydrated candidate object with quality metadata."""
    candidate_id: str
    profile: CandidateProfile
    career_history: list[CareerEntry] = Field(default_factory=list)
    education: list[Education] = Field(default_factory=list)
    skills: list[str] = Field(default_factory=list)
    redrob_signals: RedrobSignals = Field(default_factory=RedrobSignals)
    quality: QualityMetadata = Field(default_factory=QualityMetadata)


class JobDescription(BaseModel):
    """Parsed job description with structured sections."""
    title: Optional[str] = None
    company: Optional[str] = None
    sections: dict[str, str] = Field(default_factory=dict)
    required_skills: list[str] = Field(default_factory=list)
    preferred_skills: list[str] = Field(default_factory=list)
    min_experience: Optional[int] = None
    location: Optional[str] = None


class SubmissionSpec(BaseModel):
    """Parsed submission specification."""
    output_fields: list[str] = Field(default_factory=list)
    ranking_rules: list[str] = Field(default_factory=list)
    constraints: list[str] = Field(default_factory=list)


class IngestionStats(BaseModel):
    """Aggregate statistics from the ingestion pipeline."""
    total_candidates: int = 0
    valid_candidates: int = 0
    honeypot_count: int = 0
    parse_errors: int = 0
    missing_value_summary: dict[str, int] = Field(default_factory=dict)
    files_loaded: list[str] = Field(default_factory=list)

"""Candidate model – database-backed candidate records."""
from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Float, Integer, String, Text
from sqlalchemy.dialects.sqlite import JSON

from backend.app.db.session import Base


class Candidate(Base):
    __tablename__ = "candidates"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(255), nullable=False, index=True)
    email = Column(String(255), unique=True, index=True, nullable=True)
    phone = Column(String(50), nullable=True)
    location = Column(String(255), nullable=True)
    country = Column(String(100), nullable=True)
    headline = Column(String(500), nullable=True)
    years_experience = Column(Float, nullable=True)
    skills = Column(JSON, default=list)
    education = Column(JSON, default=list)
    career_history = Column(JSON, default=list)
    resume_url = Column(String(500), nullable=True)
    source = Column(String(100), nullable=True)  # linkedin, manual, upload
    status = Column(String(50), default="active")  # active | archived | rejected
    notes = Column(Text, nullable=True)
    created_by = Column(Integer, nullable=True)  # FK → users.id (soft ref)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

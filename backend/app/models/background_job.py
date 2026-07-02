"""BackgroundJob model – generic async job tracking."""
from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Float, Integer, String, Text

from backend.app.db.session import Base


class BackgroundJob(Base):
    __tablename__ = "background_jobs"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    job_type = Column(String(100), nullable=False)  # ranking | export | ingestion
    status = Column(String(50), default="pending")  # pending | running | completed | failed
    progress = Column(Float, default=0.0)  # 0.0 – 1.0
    result = Column(Text, nullable=True)  # JSON string of results
    error = Column(Text, nullable=True)
    created_by = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)

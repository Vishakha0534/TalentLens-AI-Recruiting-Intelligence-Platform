"""ExportJob model – tracks data export tasks."""
from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Integer, String
from sqlalchemy.dialects.sqlite import JSON

from backend.app.db.session import Base


class ExportJob(Base):
    __tablename__ = "export_jobs"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    export_type = Column(String(50), nullable=False, default="csv")  # csv | json | xlsx
    status = Column(String(50), default="pending")  # pending | processing | completed | failed
    file_path = Column(String(500), nullable=True)
    filters = Column(JSON, default=dict)
    record_count = Column(Integer, default=0)
    error_message = Column(String(500), nullable=True)
    created_by = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    completed_at = Column(DateTime, nullable=True)

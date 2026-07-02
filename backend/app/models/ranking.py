"""Ranking and RankingResult models."""
from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Float, Integer, String, Text
from sqlalchemy.dialects.sqlite import JSON

from backend.app.db.session import Base


class Ranking(Base):
    __tablename__ = "rankings"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(255), nullable=False)
    dataset_id = Column(Integer, nullable=True)
    criteria = Column(JSON, default=dict)  # {"skill_weight": 0.4, "exp_weight": 0.3, ...}
    status = Column(String(50), default="pending")  # pending | processing | completed | failed
    total_candidates = Column(Integer, default=0)
    created_by = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )


class RankingResult(Base):
    __tablename__ = "ranking_results"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    ranking_id = Column(Integer, nullable=False, index=True)
    candidate_id = Column(Integer, nullable=False, index=True)
    score = Column(Float, nullable=False, default=0.0)
    rank = Column(Integer, nullable=True)
    details = Column(JSON, default=dict)  # breakdown by criteria
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

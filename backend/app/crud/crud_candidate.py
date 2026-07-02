"""CRUD operations for Candidate model."""
from typing import List, Optional

from sqlalchemy import or_
from sqlalchemy.orm import Session

from backend.app.crud.base import CRUDBase
from backend.app.models.candidate import Candidate
from backend.app.schemas.candidate import CandidateCreate, CandidateUpdate


class CRUDCandidate(CRUDBase[Candidate, CandidateCreate, CandidateUpdate]):
    """Extended CRUD for Candidate with search support."""

    def search(
        self,
        db: Session,
        *,
        name: Optional[str] = None,
        location: Optional[str] = None,
        min_experience: Optional[float] = None,
        max_experience: Optional[float] = None,
        status: Optional[str] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> tuple[List[Candidate], int]:
        """Search candidates with filters."""
        query = db.query(Candidate)
        if name:
            query = query.filter(Candidate.name.ilike(f"%{name}%"))
        if location:
            query = query.filter(Candidate.location.ilike(f"%{location}%"))
        if min_experience is not None:
            query = query.filter(Candidate.years_experience >= min_experience)
        if max_experience is not None:
            query = query.filter(Candidate.years_experience <= max_experience)
        if status:
            query = query.filter(Candidate.status == status)
        total = query.count()
        results = query.offset(skip).limit(limit).all()
        return results, total


crud_candidate = CRUDCandidate(Candidate)

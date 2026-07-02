from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
import json

from backend.app.db.session import get_db
from backend.app.models.ranking import Ranking

router = APIRouter(prefix="/jobs", tags=["jobs"])

class JobCreateRequest(BaseModel):
    raw_text: str

class JobResponse(BaseModel):
    id: int
    title: str
    company: str | None = None
    raw_text: str

    model_config = {"from_attributes": True}


@router.post("/", response_model=JobResponse)
def create_job(request: JobCreateRequest, db: Session = Depends(get_db)):
    """Upload and parse a new Job Description."""
    title_line = request.raw_text.splitlines()[0] if request.raw_text else "New Job"
    
    # We treat Job creation as initializing a new Ranking process
    ranking = Ranking(
        name=title_line[:255],
        criteria={"raw_text": request.raw_text}
    )
    db.add(ranking)
    db.commit()
    db.refresh(ranking)
    
    return {
        "id": ranking.id,
        "title": ranking.name,
        "raw_text": request.raw_text
    }

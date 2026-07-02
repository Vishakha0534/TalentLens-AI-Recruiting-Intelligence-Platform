import json
import logging
from typing import List
from fastapi import APIRouter, Depends, UploadFile, File
from sqlalchemy.orm import Session
from pydantic import BaseModel
import uuid

from backend.app.db.session import get_db
from backend.app.models.dataset import Dataset
from backend.app.models.candidate import Candidate as DBCandidate

router = APIRouter(prefix="/datasets", tags=["datasets"])
logger = logging.getLogger(__name__)

class DatasetUploadResponse(BaseModel):
    id: int
    inserted_count: int
    skipped_count: int

@router.post("/upload", response_model=DatasetUploadResponse)
async def upload_dataset(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """Upload a JSON file containing candidates."""
    content = await file.read()
    data = json.loads(content)
    
    if not isinstance(data, list):
        data = [data]

    # Create dataset record
    dataset = Dataset(
        name=file.filename,
        source="upload",
        file_path=file.filename,
        candidate_count=len(data)
    )
    db.add(dataset)
    db.commit()
    db.refresh(dataset)

    inserted = 0
    skipped = 0

    for raw_cand in data:
        try:
            # Map raw fields to DBCandidate
            # The ingestion json has 'candidate_id', 'profile', 'education', etc.
            profile = raw_cand.get("profile", {})
            
            db_cand = DBCandidate(
                name=profile.get("name", "Unknown Candidate"),
                email=profile.get("contact", {}).get("email") or f"{uuid.uuid4()}@example.com",
                location=profile.get("location"),
                headline=profile.get("current_title"),
                years_experience=raw_cand.get("total_years_experience", 0),
                skills=raw_cand.get("skills", []),
                education=raw_cand.get("education", []),
                career_history=raw_cand.get("career_history", []),
                source="upload",
                notes=str(raw_cand.get("candidate_id", ""))
            )
            db.add(db_cand)
            inserted += 1
        except Exception as e:
            logger.error(f"Error inserting candidate: {e}")
            skipped += 1

    db.commit()

    # Link candidate_count
    dataset.candidate_count = inserted
    db.commit()

    return {
        "id": dataset.id,
        "inserted_count": inserted,
        "skipped_count": skipped
    }

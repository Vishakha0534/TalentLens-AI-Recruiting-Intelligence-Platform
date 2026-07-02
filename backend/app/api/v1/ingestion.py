"""REST API endpoints for the data ingestion pipeline."""
from __future__ import annotations
from fastapi import APIRouter, HTTPException, Query
from backend.services.dataset_loader import get_dataset_loader

router = APIRouter(prefix="/ingestion", tags=["ingestion"])


def _loader():
    return get_dataset_loader()


@router.get("/status")
def ingestion_status():
    """Get ingestion pipeline status."""
    loader = _loader()
    return {
        "loaded": loader.is_loaded,
        "data_dir": str(loader.data_dir),
        "stats": loader.get_stats().model_dump() if loader.is_loaded else None,
    }


@router.get("/candidates")
def list_candidates(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    honeypot_only: bool = Query(False),
):
    """List parsed candidates with pagination."""
    candidates = _loader().get_candidates()
    if honeypot_only:
        candidates = [c for c in candidates if c.quality.is_honeypot]
    total = len(candidates)
    start = (page - 1) * page_size
    end = start + page_size
    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "candidates": [c.model_dump() for c in candidates[start:end]],
    }


@router.get("/candidates/{candidate_id}")
def get_candidate(candidate_id: str):
    """Get a single candidate by ID."""
    candidate = _loader().get_candidate(candidate_id)
    if not candidate:
        raise HTTPException(status_code=404, detail=f"Candidate {candidate_id} not found")
    return candidate.model_dump()


@router.get("/job-description")
def get_job_description():
    """Get the parsed job description."""
    jd = _loader().get_job_description()
    if not jd:
        raise HTTPException(status_code=404, detail="Job description not loaded")
    return jd.model_dump()


@router.get("/schema")
def get_schema():
    """Get the loaded candidate schema."""
    schema = _loader().get_schema()
    if not schema:
        raise HTTPException(status_code=404, detail="Schema not loaded")
    return schema


@router.get("/stats")
def get_stats():
    """Get ingestion statistics."""
    return _loader().get_stats().model_dump()


@router.post("/reload")
def reload_dataset():
    """Trigger a dataset reload from disk."""
    stats = _loader().reload()
    return {"message": "Dataset reloaded successfully", "stats": stats.model_dump()}

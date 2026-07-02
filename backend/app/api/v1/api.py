from fastapi import APIRouter
from backend.app.api.v1.auth import router as auth_router
from backend.app.api.v1.ingestion import router as ingestion_router
from backend.app.api.v1.job import router as job_router
from backend.app.api.v1.dataset import router as dataset_router
from backend.app.api.v1.ranking import router as ranking_router

api_router = APIRouter()
api_router.include_router(auth_router)
api_router.include_router(ingestion_router)
api_router.include_router(job_router)
api_router.include_router(dataset_router)
api_router.include_router(ranking_router)

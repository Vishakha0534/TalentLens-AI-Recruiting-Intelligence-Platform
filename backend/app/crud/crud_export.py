"""CRUD operations for ExportJob model."""
from backend.app.crud.base import CRUDBase
from backend.app.models.export_job import ExportJob
from backend.app.schemas.export import ExportRequest

crud_export = CRUDBase[ExportJob, ExportRequest, ExportRequest](ExportJob)

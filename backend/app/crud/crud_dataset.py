"""CRUD operations for Dataset model."""
from backend.app.crud.base import CRUDBase
from backend.app.models.dataset import Dataset
from backend.app.schemas.dataset import DatasetCreate, DatasetUpdate

crud_dataset = CRUDBase[Dataset, DatasetCreate, DatasetUpdate](Dataset)

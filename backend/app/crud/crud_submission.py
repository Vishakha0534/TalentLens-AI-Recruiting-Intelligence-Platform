"""CRUD operations for Submission model."""
from backend.app.crud.base import CRUDBase
from backend.app.models.submission import Submission
from backend.app.schemas.submission import SubmissionCreate

crud_submission = CRUDBase[Submission, SubmissionCreate, SubmissionCreate](Submission)

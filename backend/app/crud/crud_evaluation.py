"""CRUD operations for Evaluation model."""
from backend.app.crud.base import CRUDBase
from backend.app.models.evaluation import Evaluation
from backend.app.schemas.evaluation import EvaluationCreate, EvaluationUpdate

crud_evaluation = CRUDBase[Evaluation, EvaluationCreate, EvaluationUpdate](Evaluation)

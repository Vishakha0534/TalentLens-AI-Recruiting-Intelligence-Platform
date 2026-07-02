"""CRUD package – re-exports all CRUD instances."""
from backend.app.crud.crud_user import crud_user  # noqa: F401
from backend.app.crud.crud_candidate import crud_candidate  # noqa: F401
from backend.app.crud.crud_dataset import crud_dataset  # noqa: F401
from backend.app.crud.crud_ranking import crud_ranking  # noqa: F401
from backend.app.crud.crud_evaluation import crud_evaluation  # noqa: F401
from backend.app.crud.crud_submission import crud_submission  # noqa: F401
from backend.app.crud.crud_export import crud_export  # noqa: F401

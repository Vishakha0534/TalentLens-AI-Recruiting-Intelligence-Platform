# Import all the models, so that Base has them before being
# imported by Alembic or API session builders
from backend.app.db.session import Base  # noqa
from backend.app.models.user import User  # noqa
from backend.app.models.candidate import Candidate  # noqa
from backend.app.models.dataset import Dataset  # noqa
from backend.app.models.ranking import Ranking, RankingResult  # noqa
from backend.app.models.evaluation import Evaluation  # noqa
from backend.app.models.submission import Submission  # noqa
from backend.app.models.export_job import ExportJob  # noqa
from backend.app.models.background_job import BackgroundJob  # noqa


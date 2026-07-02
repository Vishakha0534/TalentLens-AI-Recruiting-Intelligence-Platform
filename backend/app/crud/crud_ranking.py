"""CRUD operations for Ranking and RankingResult models."""
from typing import List

from sqlalchemy.orm import Session

from backend.app.crud.base import CRUDBase
from backend.app.models.ranking import Ranking, RankingResult
from backend.app.schemas.ranking import RankingCreate


class CRUDRanking(CRUDBase[Ranking, RankingCreate, RankingCreate]):

    def get_results(
        self, db: Session, *, ranking_id: int
    ) -> List[RankingResult]:
        return (
            db.query(RankingResult)
            .filter(RankingResult.ranking_id == ranking_id)
            .order_by(RankingResult.rank.asc())
            .all()
        )


crud_ranking = CRUDRanking(Ranking)

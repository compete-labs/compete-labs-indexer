from typing import Any, List, Optional

from sqlmodel import select
from sqlalchemy import delete
from sqlmodel.ext.asyncio.session import AsyncSession

from app.configs.database import AsyncSessionLocal
from app.models.case_submission import CaseSubmissionModel


def _case_text(item: Any) -> str:
    """Ambil teks case dari string atau dict metadata."""
    if isinstance(item, dict):
        return str(
            item.get("case")
            or item.get("title")
            or item.get("description")
            or ""
        ).strip()
    return str(item or "").strip()


class CaseSubmissionDatabases:
    @staticmethod
    async def replace_cases(
        competition_id: str,
        cases: List[Any],
        session: Optional[AsyncSession] = None,
    ) -> List[CaseSubmissionModel]:
        """Ganti seluruh case_submission milik satu competition.

        `competition_id` adalah PK ULID CompetitionModel (competition.id),
        bukan id on-chain.
        """

        async def _impl(db: AsyncSession) -> List[CaseSubmissionModel]:
            await db.exec(
                delete(CaseSubmissionModel).where(
                    CaseSubmissionModel.competition_id == competition_id
                )
            )

            created: List[CaseSubmissionModel] = []
            for item in cases or []:
                text = _case_text(item)
                if not text:
                    continue
                row = CaseSubmissionModel(case=text, competition_id=competition_id)
                db.add(row)
                created.append(row)

            await db.commit()
            for row in created:
                await db.refresh(row)
            return created

        if session is not None:
            return await _impl(session)

        async with AsyncSessionLocal() as db:
            return await _impl(db)

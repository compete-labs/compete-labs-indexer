from typing import Any, Dict, List, Optional

from sqlmodel import select
from sqlalchemy import delete
from sqlmodel.ext.asyncio.session import AsyncSession

from app.configs.database import AsyncSessionLocal
from app.models.evaluation_criteria import EvaluationCriteriaModel
from app.models.rubric_level import RubricLevelModel


def _criteria_text(item: Dict[str, Any]) -> str:
    return str(item.get("criteria") or item.get("name") or "").strip()


def _criteria_instruction(item: Dict[str, Any]) -> str:
    return str(
        item.get("instruction")
        or item.get("intruksi")
        or item.get("focus")
        or ""
    ).strip()


def _criteria_weight(item: Dict[str, Any]) -> str:
    weight = item.get("weight")
    if weight is None:
        return "0"
    return str(weight).strip() or "0"


def _rubric_items(item: Dict[str, Any]) -> List[Any]:
    raw = (
        item.get("rubricLevels")
        or item.get("rubric_levels")
        or item.get("rubric")
        or []
    )
    if isinstance(raw, dict):
        return list(raw.values())
    if isinstance(raw, list):
        return raw
    return []


def _rubric_text(level: Any) -> str:
    if isinstance(level, dict):
        return str(level.get("criteria") or level.get("description") or "")
    return str(level or "")


class EvaluationCriteriaDatabases:
    @staticmethod
    async def replace_for_competition(
        competition_id: str,
        evaluation_criteria: List[Dict[str, Any]],
        session: Optional[AsyncSession] = None,
    ) -> List[EvaluationCriteriaModel]:
        """Ganti seluruh evaluation_criteria + rubric_level milik satu competition.

        `competition_id` adalah PK ULID CompetitionModel (competition.id),
        bukan id on-chain.
        """

        async def _impl(db: AsyncSession) -> List[EvaluationCriteriaModel]:
            existing_ids = (
                await db.exec(
                    select(EvaluationCriteriaModel.id).where(
                        EvaluationCriteriaModel.competition_id == competition_id
                    )
                )
            ).all()

            if existing_ids:
                await db.exec(
                    delete(RubricLevelModel).where(
                        RubricLevelModel.evaluation_criteria_id.in_(list(existing_ids))
                    )
                )
                await db.exec(
                    delete(EvaluationCriteriaModel).where(
                        EvaluationCriteriaModel.competition_id == competition_id
                    )
                )
                await db.commit()

            created: List[EvaluationCriteriaModel] = []
            for item in evaluation_criteria or []:
                if not isinstance(item, dict):
                    continue
                text = _criteria_text(item)
                if not text:
                    continue

                row = EvaluationCriteriaModel(
                    criteria=text,
                    instruction=_criteria_instruction(item),
                    weight=_criteria_weight(item),
                    competition_id=competition_id,
                )
                db.add(row)
                # Flush agar PK (ULID) terbentuk sebelum insert rubric_level.
                await db.flush()

                for level in _rubric_items(item):
                    rubric_text = _rubric_text(level)
                    if not rubric_text.strip():
                        continue
                    db.add(
                        RubricLevelModel(
                            criteria=rubric_text,
                            evaluation_criteria_id=row.id,
                        )
                    )
                    # Flush per level supaya level auto-increment berurutan (0, 1, 2, ...).
                    await db.flush()

                created.append(row)

            await db.commit()
            for row in created:
                await db.refresh(row)
            return created

        if session is not None:
            return await _impl(session)

        async with AsyncSessionLocal() as db:
            return await _impl(db)

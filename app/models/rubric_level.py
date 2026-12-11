from datetime import datetime
from typing import Optional, TYPE_CHECKING
from sqlmodel import Field, SQLModel, Relationship, select
from sqlalchemy import Column, DateTime, Text, Integer, event
from sqlalchemy.sql import func
from app.utils import generate_ulid

if TYPE_CHECKING:
    from app.models.evaluation_criteria import EvaluationCriteriaModel


class RubricLevelModel(SQLModel, table=True):
    __tablename__ = "rubric_level"

    id: str = Field(default_factory=generate_ulid, primary_key=True)
    # Auto-increment per evaluation criteria, starts at 0.
    level: int = Field(sa_column=Column(Integer, nullable=False, default=0))
    criteria: str = Field(sa_column=Column(Text, nullable=False))
    evaluation_criteria_id: str = Field(
        foreign_key="evaluation_criteria.id", index=True
    )

    created_at: Optional[datetime] = Field(
        default=None,
        sa_column=Column(
            DateTime(timezone=True), server_default=func.now(), nullable=False
        ),
    )
    updated_at: Optional[datetime] = Field(
        default=None,
        sa_column=Column(
            DateTime(timezone=True),
            server_default=func.now(),
            onupdate=func.now(),
            nullable=True,
        ),
    )
    deleted_at: Optional[datetime] = Field(
        default=None,
        sa_column=Column(DateTime(timezone=True), nullable=True),
    )

    evaluation_criteria: Optional["EvaluationCriteriaModel"] = Relationship(
        back_populates="rubric_levels"
    )


@event.listens_for(RubricLevelModel, "before_insert")
def _assign_rubric_level(mapper, connection, target: "RubricLevelModel") -> None:
    """Assign the next level for the parent criteria (0, 1, 2, ...)."""
    table = RubricLevelModel.__table__
    max_level = connection.execute(
        select(func.max(table.c.level)).where(
            table.c.evaluation_criteria_id == target.evaluation_criteria_id
        )
    ).scalar()
    target.level = 0 if max_level is None else int(max_level) + 1

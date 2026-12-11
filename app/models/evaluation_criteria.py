from datetime import datetime
from typing import Optional, TYPE_CHECKING, List
from sqlmodel import Field, SQLModel, Relationship
from sqlalchemy import Column, DateTime, Text
from sqlalchemy.sql import func
from app.utils import generate_ulid

if TYPE_CHECKING:
    from app.models.competition import CompetitionModel
    from app.models.rubric_level import RubricLevelModel


class EvaluationCriteriaModel(SQLModel, table=True):
    __tablename__ = "evaluation_criteria"

    id: str = Field(default_factory=generate_ulid, primary_key=True)
    criteria: str = Field(sa_column=Column(Text, nullable=False))
    instruction: str = Field(sa_column=Column(Text, nullable=False))
    weight: str = Field(nullable=False)
    competition_id: str = Field(foreign_key="competition.id", index=True)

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

    competition: Optional["CompetitionModel"] = Relationship(
        back_populates="evaluation_criterias"
    )
    rubric_levels: List["RubricLevelModel"] = Relationship(
        back_populates="evaluation_criteria"
    )

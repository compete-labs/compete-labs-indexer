from datetime import datetime
from typing import Optional, Dict, Any, TYPE_CHECKING
from sqlmodel import Field, SQLModel, Relationship
from sqlalchemy import Column, DateTime, JSON
from sqlalchemy.sql import func
from app.utils import generate_ulid

if TYPE_CHECKING:
    from app.models.submission_project import SubmissionProjectModel


class ScoringCacheModel(SQLModel, table=True):
    __tablename__ = "scoring_cache"

    id: str = Field(default_factory=generate_ulid, primary_key=True)
    scoring_hash: str = Field(index=True, nullable=False)
    result: Dict[str, Any] = Field(
        sa_column=Column("result", JSON, nullable=False)
    )
    # 1:1 → submission_project.id
    submission_project_id: str = Field(
        foreign_key="submission_project.id", unique=True, nullable=False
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

    submission_project: Optional["SubmissionProjectModel"] = Relationship(
        back_populates="scoring_cache"
    )

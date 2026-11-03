from datetime import datetime
from typing import Optional, List, Dict, Any, TYPE_CHECKING
from sqlmodel import Field, SQLModel, Relationship
from sqlalchemy import Column, DateTime, Text, ForeignKeyConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.sql import func
from app.utils import generate_ulid

try:
    from pgvector.sqlalchemy import Vector
except ImportError:
    from sqlalchemy.types import UserDefinedType

    class Vector(UserDefinedType):
        cache_ok = True

        def __init__(self, dim=None):
            super().__init__()
            self.dim = dim

        def get_col_spec(self, **kw):
            if self.dim is None:
                return "VECTOR"
            return f"VECTOR({self.dim})"


if TYPE_CHECKING:
    from app.models.competition import CompetitionModel


class CompetitionEmbeddingModel(SQLModel, table=True):
    __tablename__ = "competition_embedding"
    __table_args__ = (
        ForeignKeyConstraint(
            ["competition_id"],
            ["competition.id"],
            name="fk_competition_embedding_competition",
            ondelete="CASCADE",
        ),
    )

    id: str = Field(default_factory=generate_ulid, primary_key=True, max_length=255)
    content: str = Field(sa_column=Column(Text, nullable=False))
    embedding: Optional[List[float]] = Field(
        default=None, sa_column=Column(Vector(384), nullable=True)
    )
    metadata_: Optional[Dict[str, Any]] = Field(
        default=None,
        alias="metadata",
        sa_column=Column("metadata", JSONB, nullable=True),
    )
    competition_id: str = Field(nullable=False, max_length=255)
    chunk_type: Optional[str] = Field(default=None, max_length=100)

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
        back_populates="competition_embeddings"
    )

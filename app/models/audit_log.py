from datetime import datetime
from typing import TYPE_CHECKING,Any
from sqlalchemy import (String,Integer,ForeignKey,DateTime,Index,func)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped,mapped_column,relationship

from app.db.base import Base  
if TYPE_CHECKING:
    from app.models.user import User

class AuditLog(Base):

    __tablename__ = "audit_logs"

    __table_args__ = (
        Index(
            "ix_audit_entity",
            "entity_type",
            "entity_id"
        ),
    )

    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    actor_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    action: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    entity_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    entity_id: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    details: Mapped[dict[str, Any] | None] = mapped_column(
        JSONB(none_as_null=True),
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    actor: Mapped["User"] = relationship(
        "User",
        back_populates="audit_logs"
    )
      

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    ForeignKey,
    DateTime,
    Index,
    CheckConstraint,
    func,
    text
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.shipment import Shipment
    from app.models.delivery_agent import DeliveryAgent
    from app.models.user import User


class ShipmentAssignment(Base):

    __tablename__ = "shipment_assignments"

    __table_args__ = (
        Index(
            "uq_shipment_active_assignment",
            "shipment_id",
            unique=True,
            postgresql_where=text("ended_at IS NULL")
        ),
        Index(
            "ix_assignment_agent_workload",
            "agent_id",
            "ended_at"
        ),
        CheckConstraint(
            "ended_at IS NULL OR ended_at >= created_at",
            name="ck_assignment_valid_end_time"
        ),
    )

    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    shipment_id: Mapped[int] = mapped_column(
        ForeignKey("shipments.id"),
        nullable=False,
        index=True
    )

    agent_id: Mapped[int] = mapped_column(
        ForeignKey("delivery_agents.id"),
        nullable=False
    )

    assigned_by: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    ended_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    shipment: Mapped["Shipment"] = relationship(
        "Shipment",
        back_populates="assignments"
    )

    agent: Mapped["DeliveryAgent"] = relationship(
        "DeliveryAgent",
        back_populates="assignments"
    )

    administrator: Mapped["User"] = relationship(
        "User",
        back_populates="created_assignments"
    )

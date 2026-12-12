
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    ForeignKey,
    DateTime,
    Text,
    Index,
    Enum as SAEnum,
    func
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.core.enums import ShipmentStatus

if TYPE_CHECKING:
    from app.models.shipment import Shipment
    from app.models.user import User


class TrackingEvent(Base):

    __tablename__ = "tracking_events"

    __table_args__ = (
        Index(
            "ix_tracking_shipment_created",
            "shipment_id",
            "created_at"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    shipment_id: Mapped[int] = mapped_column(
        ForeignKey("shipments.id"),
        nullable=False
    )

    previous_status: Mapped[ShipmentStatus | None] = mapped_column(
        SAEnum(ShipmentStatus, name="shipment_status"),
        nullable=True
    )

    new_status: Mapped[ShipmentStatus] = mapped_column(
        SAEnum(ShipmentStatus, name="shipment_status"),
        nullable=False
    )

    changed_by: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False
    )

    remarks: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    shipment: Mapped["Shipment"] = relationship(
        "Shipment",
        back_populates="tracking_events"
    )

    actor: Mapped["User"] = relationship(
        "User",
        back_populates="tracking_events"
    )

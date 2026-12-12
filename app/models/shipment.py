
from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import (
    String,
    Text,
    Numeric,
    DateTime,
    ForeignKey,
    CheckConstraint,
    Index,
    Enum as SAEnum
)
from app.models.shipment_assignment import ShipmentAssignment
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.db.mixins import TimestampMixin
from app.core.enums import ShipmentStatus, ShipmentPriority

if TYPE_CHECKING:
    from app.models.user import User
    from app.models.shipment_assignment import ShipmentAssignment
    from app.models.tracking_event import TrackingEvent

class Shipment(TimestampMixin, Base):

    __tablename__ = "shipments"

    __table_args__ = (
        CheckConstraint(
            "weight_kg > 0",
            name="ck_shipment_positive_weight"
        ),
        Index(
            "ix_shipment_status_priority",
            "status",
            "priority"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    tracking_number: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False
    )

    sender_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )
    assignments: Mapped[list["ShipmentAssignment"]] = relationship(
    "ShipmentAssignment",
    back_populates="shipment"
    )
    recipient_name: Mapped[str] = mapped_column(
        String(100), nullable=False
    )

    recipient_phone: Mapped[str] = mapped_column(
        String(20), nullable=False
    )

    package_description: Mapped[str] = mapped_column(
        String(255), nullable=False
    )

    weight_kg: Mapped[Decimal] = mapped_column(
        Numeric(8, 2), nullable=False
    )

    origin_city: Mapped[str] = mapped_column(
        String(100), nullable=False
    )

    pickup_address: Mapped[str] = mapped_column(
        Text, nullable=False
    )

    destination_city: Mapped[str] = mapped_column(
        String(100), nullable=False
    )

    delivery_address: Mapped[str] = mapped_column(
        Text, nullable=False
    )

    priority: Mapped[ShipmentPriority] = mapped_column(
        SAEnum(ShipmentPriority, name="shipment_priority"),
        default=ShipmentPriority.NORMAL,
        nullable=False
    )

    status: Mapped[ShipmentStatus] = mapped_column(
        SAEnum(ShipmentStatus, name="shipment_status"),
        default=ShipmentStatus.CREATED,
        nullable=False
    )
    tracking_events: Mapped[list["TrackingEvent"]] = relationship(
    "TrackingEvent",
    back_populates="shipment"
    )

    estimated_delivery_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        index=True
    )

    delivered_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    sender: Mapped["User"] = relationship(
        "User",
        back_populates="shipments"
    )

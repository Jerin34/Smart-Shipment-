from sqlalchemy import (
    String,
    Integer,
    Boolean,
    ForeignKey,
    CheckConstraint,
    Index,
)
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from app.models.user import User
    from app.models.shipment_assignment import ShipmentAssignment
from app.db.base import Base    
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.mixins import TimestampMixin


class DeliveryAgent(TimestampMixin, Base):

    __tablename__ = "delivery_agents"

    __table_args__ = (
        CheckConstraint(
            "max_capacity > 0",
            name="ck_agent_positive_capacity"
        ),
        Index(
            "ix_agent_city_availability",
            "service_city",
            "is_available"
        ),
    )

    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        unique=True,
        nullable=False
    )

    vehicle_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    service_city: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    max_capacity: Mapped[int] = mapped_column(
        Integer,
        default=10,
        nullable=False
    )
    assignments: Mapped[list["ShipmentAssignment"]] = relationship(
    "ShipmentAssignment",
    back_populates="agent"
    )

    is_available: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False
    )
    

    user: Mapped["User"] = relationship(
        "User",
        back_populates="delivery_agent"
    )

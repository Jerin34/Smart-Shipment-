from sqlalchemy import String,Boolean,Enum as SAEnum
from sqlalchemy.orm import Mapped,mapped_column,relationship
from app.db.base import Base
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.delivery_agent import DeliveryAgent
    from app.models.shipment import Shipment
    from app.models.shipment_assignment import ShipmentAssignment
    from app.models.tracking_event import TrackingEvent
    from app.models.audit_log import AuditLog
    
from app.db.mixins import TimestampMixin
from app.core.enums import UserRole
class User(TimestampMixin,Base):
    __tablename__= "users"
    
    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        nullable=False
    )

    password_hash: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    role: Mapped[UserRole] = mapped_column(
        SAEnum(UserRole, name="user_role"),
        default=UserRole.CUSTOMER,
        nullable=False
    )
    delivery_agent: Mapped["DeliveryAgent | None"] = relationship(
    "DeliveryAgent",
    back_populates="user",
    uselist=False
    )
    shipments: Mapped[list["Shipment"]] = relationship(
    "Shipment",
    back_populates="sender"
    )
    tracking_events:Mapped[list["TrackingEvent"]] = relationship(
    "TrackingEvent",
    back_populates="actor"
    )
    audit_logs: Mapped[list["AuditLog"]] = relationship(
    "AuditLog",
    back_populates="actor"
    )
    created_assignments: Mapped[list["ShipmentAssignment"]] = relationship(
    "ShipmentAssignment",
    back_populates="administrator"
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False
    )

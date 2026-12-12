
"""create initial shipment management schema

Revision ID: a57aa7035425
Revises:
Create Date: 2026-12-12 21:31:48.588005
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# Revision identifiers
revision: str = "a57aa7035425"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


# PostgreSQL enum definitions

user_role_enum = postgresql.ENUM(
    "ADMIN",
    "CUSTOMER",
    "DELIVERY_AGENT",
    name="user_role",
    create_type=False
)

shipment_priority_enum = postgresql.ENUM(
    "LOW",
    "NORMAL",
    "HIGH",
    name="shipment_priority",
    create_type=False
)

shipment_status_enum = postgresql.ENUM(
    "CREATED",
    "ASSIGNED",
    "PICKED_UP",
    "IN_TRANSIT",
    "OUT_FOR_DELIVERY",
    "DELIVERED",
    "FAILED",
    "CANCELLED",
    name="shipment_status",
    create_type=False
)


def upgrade() -> None:
    """Upgrade schema."""

    # Create PostgreSQL enum types once
    bind = op.get_bind()

    user_role_enum.create(bind, checkfirst=True)
    shipment_priority_enum.create(bind, checkfirst=True)
    shipment_status_enum.create(bind, checkfirst=True)

    # =====================================
    # 1. USERS
    # =====================================

    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(100), nullable=False),
        sa.Column("email", sa.String(255), nullable=False),
        sa.Column("password_hash", sa.String(255), nullable=False),
        sa.Column("role", user_role_enum, nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("email")
    )

    # =====================================
    # 2. AUDIT LOGS
    # =====================================

    op.create_table(
        "audit_logs",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("actor_id", sa.Integer(), nullable=False),
        sa.Column("action", sa.String(100), nullable=False),
        sa.Column("entity_type", sa.String(50), nullable=False),
        sa.Column("entity_id", sa.Integer(), nullable=False),
        sa.Column(
            "details",
            postgresql.JSONB(
                none_as_null=True,
                astext_type=sa.Text()
            ),
            nullable=True
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False
        ),
        sa.ForeignKeyConstraint(
            ["actor_id"], ["users.id"]
        ),
        sa.PrimaryKeyConstraint("id")
    )

    op.create_index(
        "ix_audit_entity",
        "audit_logs",
        ["entity_type", "entity_id"],
        unique=False
    )

    op.create_index(
        op.f("ix_audit_logs_actor_id"),
        "audit_logs",
        ["actor_id"],
        unique=False
    )

    # =====================================
    # 3. DELIVERY AGENTS
    # =====================================

    op.create_table(
        "delivery_agents",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("vehicle_type", sa.String(50), nullable=False),
        sa.Column("service_city", sa.String(100), nullable=False),
        sa.Column("max_capacity", sa.Integer(), nullable=False),
        sa.Column("is_available", sa.Boolean(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False
        ),
        sa.CheckConstraint(
            "max_capacity > 0",
            name="ck_agent_positive_capacity"
        ),
        sa.ForeignKeyConstraint(
            ["user_id"], ["users.id"]
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id")
    )

    op.create_index(
        "ix_agent_city_availability",
        "delivery_agents",
        ["service_city", "is_available"],
        unique=False
    )

    # =====================================
    # 4. SHIPMENTS
    # =====================================

    op.create_table(
        "shipments",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("tracking_number", sa.String(50), nullable=False),
        sa.Column("sender_id", sa.Integer(), nullable=False),
        sa.Column("recipient_name", sa.String(100), nullable=False),
        sa.Column("recipient_phone", sa.String(20), nullable=False),
        sa.Column("package_description", sa.String(255), nullable=False),
        sa.Column("weight_kg", sa.Numeric(8, 2), nullable=False),
        sa.Column("origin_city", sa.String(100), nullable=False),
        sa.Column("pickup_address", sa.Text(), nullable=False),
        sa.Column("destination_city", sa.String(100), nullable=False),
        sa.Column("delivery_address", sa.Text(), nullable=False),
        sa.Column(
            "priority",
            shipment_priority_enum,
            nullable=False
        ),
        sa.Column(
            "status",
            shipment_status_enum,
            nullable=False
        ),
        sa.Column(
            "estimated_delivery_at",
            sa.DateTime(timezone=True),
            nullable=False
        ),
        sa.Column(
            "delivered_at",
            sa.DateTime(timezone=True),
            nullable=True
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False
        ),
        sa.CheckConstraint(
            "weight_kg > 0",
            name="ck_shipment_positive_weight"
        ),
        sa.ForeignKeyConstraint(
            ["sender_id"], ["users.id"]
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("tracking_number")
    )

    op.create_index(
        "ix_shipment_status_priority",
        "shipments",
        ["status", "priority"],
        unique=False
    )

    op.create_index(
        op.f("ix_shipments_estimated_delivery_at"),
        "shipments",
        ["estimated_delivery_at"],
        unique=False
    )

    op.create_index(
        op.f("ix_shipments_sender_id"),
        "shipments",
        ["sender_id"],
        unique=False
    )

    # =====================================
    # 5. SHIPMENT ASSIGNMENTS
    # =====================================

    op.create_table(
        "shipment_assignments",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("shipment_id", sa.Integer(), nullable=False),
        sa.Column("agent_id", sa.Integer(), nullable=False),
        sa.Column("assigned_by", sa.Integer(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False
        ),
        sa.Column(
            "ended_at",
            sa.DateTime(timezone=True),
            nullable=True
        ),
        sa.CheckConstraint(
            "ended_at IS NULL OR ended_at >= created_at",
            name="ck_assignment_valid_end_time"
        ),
        sa.ForeignKeyConstraint(
            ["agent_id"], ["delivery_agents.id"]
        ),
        sa.ForeignKeyConstraint(
            ["assigned_by"], ["users.id"]
        ),
        sa.ForeignKeyConstraint(
            ["shipment_id"], ["shipments.id"]
        ),
        sa.PrimaryKeyConstraint("id")
    )

    op.create_index(
        "ix_assignment_agent_workload",
        "shipment_assignments",
        ["agent_id", "ended_at"],
        unique=False
    )

    op.create_index(
        op.f("ix_shipment_assignments_shipment_id"),
        "shipment_assignments",
        ["shipment_id"],
        unique=False
    )

    op.create_index(
        "uq_shipment_active_assignment",
        "shipment_assignments",
        ["shipment_id"],
        unique=True,
        postgresql_where=sa.text("ended_at IS NULL")
    )

    # =====================================
    # 6. TRACKING EVENTS
    # =====================================

    op.create_table(
        "tracking_events",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("shipment_id", sa.Integer(), nullable=False),
        sa.Column(
            "previous_status",
            shipment_status_enum,
            nullable=True
        ),
        sa.Column(
            "new_status",
            shipment_status_enum,
            nullable=False
        ),
        sa.Column("changed_by", sa.Integer(), nullable=False),
        sa.Column("remarks", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False
        ),
        sa.ForeignKeyConstraint(
            ["changed_by"], ["users.id"]
        ),
        sa.ForeignKeyConstraint(
            ["shipment_id"], ["shipments.id"]
        ),
        sa.PrimaryKeyConstraint("id")
    )

    op.create_index(
        "ix_tracking_shipment_created",
        "tracking_events",
        ["shipment_id", "created_at"],
        unique=False
    )


def downgrade() -> None:
    """Downgrade schema."""

    # Drop tracking events
    op.drop_index(
        "ix_tracking_shipment_created",
        table_name="tracking_events"
    )
    op.drop_table("tracking_events")

    # Drop shipment assignments
    op.drop_index(
        "uq_shipment_active_assignment",
        table_name="shipment_assignments"
    )
    op.drop_index(
        op.f("ix_shipment_assignments_shipment_id"),
        table_name="shipment_assignments"
    )
    op.drop_index(
        "ix_assignment_agent_workload",
        table_name="shipment_assignments"
    )
    op.drop_table("shipment_assignments")

    # Drop shipments
    op.drop_index(
        op.f("ix_shipments_sender_id"),
        table_name="shipments"
    )
    op.drop_index(
        op.f("ix_shipments_estimated_delivery_at"),
        table_name="shipments"
    )
    op.drop_index(
        "ix_shipment_status_priority",
        table_name="shipments"
    )
    op.drop_table("shipments")

    # Drop delivery agents
    op.drop_index(
        "ix_agent_city_availability",
        table_name="delivery_agents"
    )
    op.drop_table("delivery_agents")

    # Drop audit logs
    op.drop_index(
        op.f("ix_audit_logs_actor_id"),
        table_name="audit_logs"
    )
    op.drop_index(
        "ix_audit_entity",
        table_name="audit_logs"
    )
    op.drop_table("audit_logs")

    # Drop users
    op.drop_table("users")

    # Drop PostgreSQL enum types
    # Only after all dependent tables are removed
    bind = op.get_bind()

    shipment_status_enum.drop(bind, checkfirst=True)
    shipment_priority_enum.drop(bind, checkfirst=True)
    user_role_enum.drop(bind, checkfirst=True)

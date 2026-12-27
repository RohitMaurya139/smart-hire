"""Add per-workspace email sender identity and encrypted custom SMTP columns

Revision ID: d1e2f3a4b5c6
Revises: c9d0e1f2a3b4
Create Date: 2026-12-27 11:36:00.000000
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "d1e2f3a4b5c6"
down_revision: str | None = "c9d0e1f2a3b4"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    with op.batch_alter_table("organizations", schema=None) as batch_op:
        batch_op.add_column(sa.Column("email_sender_name", sa.String(length=120), nullable=True))
        batch_op.add_column(sa.Column("email_reply_to", sa.String(length=255), nullable=True))
        batch_op.add_column(
            sa.Column(
                "custom_smtp_enabled",
                sa.Boolean(),
                nullable=False,
                server_default=sa.false(),
            )
        )
        batch_op.add_column(sa.Column("custom_smtp_host", sa.String(length=255), nullable=True))
        batch_op.add_column(
            sa.Column(
                "custom_smtp_port",
                sa.Integer(),
                nullable=False,
                server_default="587",
            )
        )
        batch_op.add_column(sa.Column("custom_smtp_username", sa.String(length=255), nullable=True))
        batch_op.add_column(sa.Column("custom_smtp_password_encrypted", sa.Text(), nullable=True))
        batch_op.add_column(
            sa.Column("custom_smtp_from_email", sa.String(length=255), nullable=True)
        )
        batch_op.add_column(
            sa.Column(
                "custom_smtp_use_tls",
                sa.Boolean(),
                nullable=False,
                server_default=sa.true(),
            )
        )


def downgrade() -> None:
    with op.batch_alter_table("organizations", schema=None) as batch_op:
        batch_op.drop_column("custom_smtp_use_tls")
        batch_op.drop_column("custom_smtp_from_email")
        batch_op.drop_column("custom_smtp_password_encrypted")
        batch_op.drop_column("custom_smtp_username")
        batch_op.drop_column("custom_smtp_port")
        batch_op.drop_column("custom_smtp_host")
        batch_op.drop_column("custom_smtp_enabled")
        batch_op.drop_column("email_reply_to")
        batch_op.drop_column("email_sender_name")

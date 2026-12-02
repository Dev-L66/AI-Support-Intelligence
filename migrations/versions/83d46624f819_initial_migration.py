"""initial migration

Revision ID: 83d46624f819
Revises: 
Create Date: 2026-12-01 15:01:03.994019

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '83d46624f819'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table("tickets",
                    sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
                    sa.Column("subject", sa.String(length=255), nullable=False),
                    sa.Column("description", sa.Text(), nullable=False),
                    sa.Column("customer_email", sa.String(length=255), nullable=False),
                    sa.Column("status", sa.String(length=10),  nullable=False),
                    sa.CheckConstraint(
                    "status IN ('open', 'in_progress', 'resolved')",
                    name="check_ticket_status"
                    ),
                    sa.PrimaryKeyConstraint("id"))
    

def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table("tickets")
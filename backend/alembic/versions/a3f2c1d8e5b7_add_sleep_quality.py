"""add sleep_quality to daily_entries

Revision ID: a3f2c1d8e5b7
Revises: 11dcd891e6ad
Create Date: 2026-03-28 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = 'a3f2c1d8e5b7'
down_revision: Union[str, Sequence[str], None] = '11dcd891e6ad'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('daily_entries', sa.Column('sleep_quality', sa.String(length=20), nullable=True))


def downgrade() -> None:
    op.drop_column('daily_entries', 'sleep_quality')

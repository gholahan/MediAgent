"""make user_id non-nullable on patient_sessions

Revision ID: 3abc6afc9161
Revises: 4127e93bdacf
Create Date: 2026-12-08 09:25:46.288465

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '3abc6afc9161'
down_revision: Union[str, None] = '4127e93bdacf'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Handle any existing rows with NULL user_id before setting NOT NULL
    op.execute("""
        DELETE FROM patient_sessions WHERE user_id IS NULL AND NOT EXISTS (SELECT 1 FROM users);
    """)
    op.execute("""
        UPDATE patient_sessions
        SET user_id = (SELECT id FROM users LIMIT 1)
        WHERE user_id IS NULL;
    """)
    op.alter_column('patient_sessions', 'user_id',
               existing_type=sa.UUID(),
               nullable=False)


def downgrade() -> None:
    op.alter_column('patient_sessions', 'user_id',
               existing_type=sa.UUID(),
               nullable=True)

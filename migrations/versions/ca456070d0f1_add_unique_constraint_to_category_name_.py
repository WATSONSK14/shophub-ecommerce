"""empty message

Revision ID: 4aa84ee2547a
Revises: 2cfa87e62d89
Create Date: 2026-02-23 23:27:05.683739

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '4aa84ee2547a'
down_revision = '2cfa87e62d89'
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table('category', schema=None) as batch_op:
        batch_op.create_unique_constraint(
            "uq_category_slug", ["slug"]
        )
        batch_op.create_unique_constraint(
            "uq_category_name", ["name"]
        )


def downgrade():
    with op.batch_alter_table('category', schema=None) as batch_op:
        batch_op.drop_constraint(
            "uq_category_slug", type_="unique"
        )
        batch_op.drop_constraint(
            "uq_category_name", type_="unique"
        )

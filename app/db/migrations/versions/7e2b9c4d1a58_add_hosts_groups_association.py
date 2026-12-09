"""add hosts_groups_association

Lets a group list individual hosts besides (or instead of) whole inbounds. Existing groups keep
working unchanged: they still reach every host of the inbounds they list.

This revision is anchored on the head of the stable release line (1a2b3c4d5e6f) on every branch of the fork, so
it keeps the same parent wherever it is applied. Newer upstream lines join it with a merge revision instead of
re-parenting it: a database migrated by one build of the fork can then move to any later build without alembic
mistaking upstream migrations it never ran for already applied ones.

Revision ID: 7e2b9c4d1a58
Revises: 1a2b3c4d5e6f
Create Date: 2026-12-09 00:00:00.000000

"""

import sqlalchemy as sa
from alembic import op

from app.db.compiles_types import SqliteCompatibleBigInteger

# revision identifiers, used by Alembic.
revision = "7e2b9c4d1a58"
down_revision = "1a2b3c4d5e6f"
branch_labels = None
depends_on = None

INDEX_NAME = "ix_hosts_groups_association_group_id_host_id"


def upgrade() -> None:
    op.create_table(
        "hosts_groups_association",
        sa.Column("host_id", SqliteCompatibleBigInteger(), nullable=False),
        sa.Column("group_id", SqliteCompatibleBigInteger(), nullable=False),
        sa.ForeignKeyConstraint(["host_id"], ["hosts.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["group_id"], ["groups.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("host_id", "group_id"),
    )
    op.create_index(INDEX_NAME, "hosts_groups_association", ["group_id", "host_id"], unique=False)


def downgrade() -> None:
    op.drop_index(INDEX_NAME, table_name="hosts_groups_association")
    op.drop_table("hosts_groups_association")

"""merge hosts_groups_association into the upstream dev line

The fork's host-based groups migration (7e2b9c4d1a58) branches off the stable release head (1a2b3c4d5e6f). This
merge joins it with the newer upstream migrations, so databases coming from either side upgrade to a single head:

* a database of the stable fork build (at 7e2b9c4d1a58) runs the upstream migrations it is missing;
* a database of upstream dev (at f3a91b62d408) runs only the host-based groups migration.

Revision ID: 9d3f6a1c5b72
Revises: f3a91b62d408, 7e2b9c4d1a58
Create Date: 2026-12-09 00:00:00.000000

"""

# revision identifiers, used by Alembic.
revision = "9d3f6a1c5b72"
down_revision = ("f3a91b62d408", "7e2b9c4d1a58")
branch_labels = None
depends_on = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass

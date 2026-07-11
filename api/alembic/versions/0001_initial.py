"""initial schema"""
from alembic import op
import sqlalchemy as sa

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table("admin_users", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("username", sa.String(100), nullable=False), sa.Column("password_hash", sa.String(255), nullable=False), sa.Column("is_active", sa.Boolean(), nullable=False), sa.Column("created_at", sa.DateTime(timezone=True), nullable=False), sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False), sa.UniqueConstraint("username"))
    op.create_index("ix_admin_users_username", "admin_users", ["username"])
    op.create_table("game_data", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("key", sa.String(120), nullable=False), sa.Column("name", sa.String(200), nullable=False), sa.Column("category", sa.String(50), nullable=False), sa.Column("version", sa.String(50), nullable=False), sa.Column("description", sa.Text()), sa.Column("format", sa.String(10), nullable=False), sa.Column("status", sa.String(20), nullable=False), sa.Column("original_filename", sa.String(255), nullable=False), sa.Column("storage_key", sa.String(255), nullable=False), sa.Column("file_size", sa.BigInteger(), nullable=False), sa.Column("sha256", sa.String(64), nullable=False), sa.Column("parsed_content", sa.JSON(), nullable=False), sa.Column("created_at", sa.DateTime(timezone=True), nullable=False), sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False), sa.UniqueConstraint("key", "version", name="uq_game_data_key_version"), sa.UniqueConstraint("storage_key"))
    op.create_index("ix_game_data_key", "game_data", ["key"]); op.create_index("ix_game_data_category", "game_data", ["category"]); op.create_index("ix_game_data_status", "game_data", ["status"]); op.create_index("ix_game_data_sha256", "game_data", ["sha256"])
    op.create_table("game_assets", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("key", sa.String(120), nullable=False), sa.Column("name", sa.String(200), nullable=False), sa.Column("category", sa.String(50), nullable=False), sa.Column("version", sa.String(50), nullable=False), sa.Column("description", sa.Text()), sa.Column("tags", sa.JSON(), nullable=False), sa.Column("asset_type", sa.String(20), nullable=False), sa.Column("original_filename", sa.String(255), nullable=False), sa.Column("storage_key", sa.String(255), nullable=False), sa.Column("mime_type", sa.String(120), nullable=False), sa.Column("file_extension", sa.String(20), nullable=False), sa.Column("file_size", sa.BigInteger(), nullable=False), sa.Column("sha256", sa.String(64), nullable=False), sa.Column("status", sa.String(20), nullable=False), sa.Column("created_at", sa.DateTime(timezone=True), nullable=False), sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False), sa.UniqueConstraint("key", "version", name="uq_game_asset_key_version"), sa.UniqueConstraint("storage_key"))
    op.create_index("ix_game_assets_key", "game_assets", ["key"]); op.create_index("ix_game_assets_category", "game_assets", ["category"]); op.create_index("ix_game_assets_status", "game_assets", ["status"]); op.create_index("ix_game_assets_sha256", "game_assets", ["sha256"]); op.create_index("ix_game_assets_asset_type", "game_assets", ["asset_type"])
    op.create_table("upload_records", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("object_type", sa.String(30), nullable=False), sa.Column("filename", sa.String(255), nullable=False), sa.Column("file_size", sa.BigInteger(), nullable=False), sa.Column("result", sa.String(20), nullable=False), sa.Column("error_message", sa.Text()), sa.Column("operator", sa.String(100), nullable=False), sa.Column("created_at", sa.DateTime(timezone=True), nullable=False))
    op.create_index("ix_upload_records_object_type", "upload_records", ["object_type"]); op.create_index("ix_upload_records_result", "upload_records", ["result"])


def downgrade():
    op.drop_table("upload_records"); op.drop_table("game_assets"); op.drop_table("game_data"); op.drop_table("admin_users")


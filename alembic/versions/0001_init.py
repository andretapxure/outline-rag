"""init tables

Revision ID: 0001_init
Revises:
Create Date: 2026-01-06
"""
from alembic import op
import sqlalchemy as sa


revision = "0001_init"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
	op.create_table(
		"documents",
		sa.Column("doc_id", sa.String(length=64), primary_key=True),
		sa.Column("title", sa.String(length=512), nullable=False),
		sa.Column("url", sa.String(length=1024), nullable=True),
		sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
		sa.Column("collection_id", sa.String(length=64), nullable=True),
		sa.Column("collection_name", sa.String(length=256), nullable=True),
		sa.Column("parent_doc_id", sa.String(length=64), nullable=True),
		sa.Column("content_markdown", sa.Text(), nullable=True),
		sa.Column("normalized_markdown", sa.Text(), nullable=True),
		sa.Column("content_hash", sa.String(length=64), nullable=True),
	)
	op.create_index("ix_documents_updated_at", "documents", ["updated_at"])

	op.create_table(
		"chunks",
		sa.Column("chunk_id", sa.String(length=128), primary_key=True),
		sa.Column("doc_id", sa.String(length=64), sa.ForeignKey("documents.doc_id"), nullable=False),
		sa.Column("title", sa.String(length=512), nullable=False),
		sa.Column("url", sa.String(length=1024), nullable=True),
		sa.Column("heading_path", sa.String(length=1024), nullable=True),
		sa.Column("text", sa.Text(), nullable=False),
		sa.Column("start_offset", sa.Integer(), nullable=True),
		sa.Column("end_offset", sa.Integer(), nullable=True),
		sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
		sa.Column("content_hash", sa.String(length=64), nullable=True),
	)
	op.create_index("ix_chunks_doc_id", "chunks", ["doc_id"])
	op.create_index("ix_chunks_updated_at", "chunks", ["updated_at"])

	op.create_table(
		"sync_state",
		sa.Column("id", sa.Integer(), primary_key=True),
		sa.Column("last_synced_at", sa.DateTime(timezone=True), nullable=True),
		sa.Column("last_full_sync_at", sa.DateTime(timezone=True), nullable=True),
	)


def downgrade() -> None:
	op.drop_table("sync_state")
	op.drop_index("ix_chunks_updated_at", table_name="chunks")
	op.drop_index("ix_chunks_doc_id", table_name="chunks")
	op.drop_table("chunks")
	op.drop_index("ix_documents_updated_at", table_name="documents")
	op.drop_table("documents")



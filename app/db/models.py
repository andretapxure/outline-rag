from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy import String, Text, DateTime, ForeignKey, Integer
from typing import Optional, List
from datetime import datetime


class Base(DeclarativeBase):
	pass


class Document(Base):
	__tablename__ = "documents"

	doc_id: Mapped[str] = mapped_column(String(64), primary_key=True)
	title: Mapped[str] = mapped_column(String(512))
	url: Mapped[Optional[str]] = mapped_column(String(1024))
	updated_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), index=True)
	collection_id: Mapped[Optional[str]] = mapped_column(String(64))
	collection_name: Mapped[Optional[str]] = mapped_column(String(256))
	parent_doc_id: Mapped[Optional[str]] = mapped_column(String(64))
	content_markdown: Mapped[Optional[str]] = mapped_column(Text())
	normalized_markdown: Mapped[Optional[str]] = mapped_column(Text())
	content_hash: Mapped[Optional[str]] = mapped_column(String(64))

	chunks: Mapped[List["Chunk"]] = relationship("Chunk", back_populates="document", cascade="all, delete-orphan")


class Chunk(Base):
	__tablename__ = "chunks"

	chunk_id: Mapped[str] = mapped_column(String(128), primary_key=True)
	doc_id: Mapped[str] = mapped_column(String(64), ForeignKey("documents.doc_id"))
	title: Mapped[str] = mapped_column(String(512))
	url: Mapped[Optional[str]] = mapped_column(String(1024))
	heading_path: Mapped[Optional[str]] = mapped_column(String(1024))
	text: Mapped[str] = mapped_column(Text())
	start_offset: Mapped[Optional[int]] = mapped_column(Integer())
	end_offset: Mapped[Optional[int]] = mapped_column(Integer())
	updated_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), index=True)
	content_hash: Mapped[Optional[str]] = mapped_column(String(64))

	document: Mapped[Document] = relationship("Document", back_populates="chunks")


class SyncState(Base):
	__tablename__ = "sync_state"

	id: Mapped[int] = mapped_column(primary_key=True)
	last_synced_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
	last_full_sync_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))



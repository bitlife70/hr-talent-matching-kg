"""Notes Database - Metadata layer for annotations.

Stores notes/annotations attached to nodes and relationships.
Uses SQLite for PoC simplicity.
"""
from datetime import datetime
from typing import Optional
from sqlalchemy import Column, String, Text, DateTime, Integer, create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker as async_sessionmaker
from config import get_settings

Base = declarative_base()


class Note(Base):
    """Note/annotation model."""
    __tablename__ = "notes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    target_type = Column(String(20), nullable=False)  # "node" or "relationship"
    target_id = Column(String(255), nullable=False)  # Neo4j element ID
    target_label = Column(String(100))  # Node label or relationship type
    content = Column(Text, nullable=False)
    author = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class NotesDB:
    """Notes database manager."""

    def __init__(self, db_url: str):
        """Initialize database connection."""
        # For sync operations
        sync_url = db_url.replace("+aiosqlite", "")
        self.sync_engine = create_engine(sync_url)
        Base.metadata.create_all(self.sync_engine)
        self.SyncSession = sessionmaker(bind=self.sync_engine)

        # For async operations
        self.async_engine = create_async_engine(db_url)
        self.AsyncSession = async_sessionmaker(
            self.async_engine,
            class_=AsyncSession,
            expire_on_commit=False
        )

    def create_note(
        self,
        target_type: str,
        target_id: str,
        content: str,
        target_label: Optional[str] = None,
        author: Optional[str] = None
    ) -> dict:
        """Create a new note."""
        with self.SyncSession() as session:
            note = Note(
                target_type=target_type,
                target_id=target_id,
                target_label=target_label,
                content=content,
                author=author
            )
            session.add(note)
            session.commit()
            session.refresh(note)
            return self._note_to_dict(note)

    def get_notes(
        self,
        target_type: Optional[str] = None,
        target_id: Optional[str] = None,
        target_label: Optional[str] = None,
        limit: int = 100
    ) -> list[dict]:
        """Get notes with optional filters."""
        with self.SyncSession() as session:
            query = session.query(Note)
            if target_type:
                query = query.filter(Note.target_type == target_type)
            if target_id:
                query = query.filter(Note.target_id == target_id)
            if target_label:
                query = query.filter(Note.target_label == target_label)
            query = query.order_by(Note.created_at.desc()).limit(limit)
            return [self._note_to_dict(n) for n in query.all()]

    def get_note_by_id(self, note_id: int) -> Optional[dict]:
        """Get a specific note by ID."""
        with self.SyncSession() as session:
            note = session.query(Note).filter(Note.id == note_id).first()
            return self._note_to_dict(note) if note else None

    def update_note(self, note_id: int, content: str) -> Optional[dict]:
        """Update a note's content."""
        with self.SyncSession() as session:
            note = session.query(Note).filter(Note.id == note_id).first()
            if not note:
                return None
            note.content = content
            note.updated_at = datetime.utcnow()
            session.commit()
            session.refresh(note)
            return self._note_to_dict(note)

    def delete_note(self, note_id: int) -> bool:
        """Delete a note."""
        with self.SyncSession() as session:
            note = session.query(Note).filter(Note.id == note_id).first()
            if not note:
                return False
            session.delete(note)
            session.commit()
            return True

    def _note_to_dict(self, note: Note) -> dict:
        """Convert Note model to dictionary."""
        return {
            "id": note.id,
            "targetType": note.target_type,
            "targetId": note.target_id,
            "targetLabel": note.target_label,
            "content": note.content,
            "author": note.author,
            "createdAt": note.created_at.isoformat() if note.created_at else None,
            "updatedAt": note.updated_at.isoformat() if note.updated_at else None
        }


# Singleton instance
_notes_db_instance: Optional[NotesDB] = None


def get_notes_db() -> NotesDB:
    """Get or create singleton NotesDB instance."""
    global _notes_db_instance
    if _notes_db_instance is None:
        settings = get_settings()
        _notes_db_instance = NotesDB(settings.notes_db_url)
    return _notes_db_instance

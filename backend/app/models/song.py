from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean
from sqlalchemy.sql import func
from ..core.database import Base


class Song(Base):
    __tablename__ = "songs"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False, index=True)
    artist = Column(String(255), nullable=True)
    key = Column(String(10), nullable=True)  # Musical key (C, D, Em, etc.)
    tempo = Column(String(50), nullable=True)  # Slow, Medium, Fast, or BPM
    genre = Column(String(100), nullable=True)
    tags = Column(Text, nullable=True)  # Comma-separated tags
    lyrics = Column(Text, nullable=True)  # Plain text lyrics for search
    notes = Column(Text, nullable=True)  # Additional notes
    google_drive_file_id = Column(String(255), nullable=True)  # PowerPoint file ID
    google_drive_file_name = Column(String(255), nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    def __repr__(self):
        return f"<Song(id={self.id}, title='{self.title}', artist='{self.artist}')>"

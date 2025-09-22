from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from ..core.database import Base


class Lineup(Base):
    __tablename__ = "lineups"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    description = Column(Text, nullable=True)
    service_date = Column(DateTime, nullable=True)
    service_type = Column(String(100), nullable=True)  # Sunday Service, Youth, etc.
    google_drive_file_id = Column(String(255), nullable=True)  # Generated PowerPoint file ID
    google_drive_file_name = Column(String(255), nullable=True)  # Generated PowerPoint filename
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationship to lineup songs
    lineup_songs = relationship("LineupSong", back_populates="lineup", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Lineup(id={self.id}, name='{self.name}')>"


class LineupSong(Base):
    __tablename__ = "lineup_songs"

    id = Column(Integer, primary_key=True, index=True)
    lineup_id = Column(Integer, ForeignKey("lineups.id"), nullable=False)
    song_id = Column(Integer, ForeignKey("songs.id"), nullable=False)
    order_index = Column(Integer, nullable=False)  # Order in the lineup
    notes = Column(Text, nullable=True)  # Special notes for this song in this lineup
    key_override = Column(String(10), nullable=True)  # Override song key for this lineup
    
    # Relationships
    lineup = relationship("Lineup", back_populates="lineup_songs")
    song = relationship("Song")

    def __repr__(self):
        return f"<LineupSong(lineup_id={self.lineup_id}, song_id={self.song_id}, order={self.order_index})>"

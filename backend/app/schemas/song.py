from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class SongBase(BaseModel):
    title: str
    artist: Optional[str] = None
    key: Optional[str] = None
    tempo: Optional[str] = None
    genre: Optional[str] = None
    tags: Optional[str] = None
    lyrics: Optional[str] = None
    notes: Optional[str] = None
    google_drive_file_id: Optional[str] = None
    google_drive_file_name: Optional[str] = None
    is_active: bool = True


class SongCreate(SongBase):
    pass


class SongUpdate(BaseModel):
    title: Optional[str] = None
    artist: Optional[str] = None
    key: Optional[str] = None
    tempo: Optional[str] = None
    genre: Optional[str] = None
    tags: Optional[str] = None
    lyrics: Optional[str] = None
    notes: Optional[str] = None
    google_drive_file_id: Optional[str] = None
    google_drive_file_name: Optional[str] = None
    is_active: Optional[bool] = None


class Song(SongBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

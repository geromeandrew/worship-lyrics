from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from .song import Song


class LineupSongBase(BaseModel):
    song_id: int
    order_index: int
    notes: Optional[str] = None
    key_override: Optional[str] = None


class LineupSongCreate(LineupSongBase):
    pass


class LineupSong(LineupSongBase):
    id: int
    lineup_id: int
    song: Song

    class Config:
        from_attributes = True


class LineupBase(BaseModel):
    name: str
    description: Optional[str] = None
    service_date: Optional[datetime] = None
    service_type: Optional[str] = None
    google_drive_file_id: Optional[str] = None
    google_drive_file_name: Optional[str] = None
    is_active: bool = True


class LineupCreate(LineupBase):
    song_ids: Optional[List[int]] = []


class LineupUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    service_date: Optional[datetime] = None
    service_type: Optional[str] = None
    google_drive_file_id: Optional[str] = None
    google_drive_file_name: Optional[str] = None
    is_active: Optional[bool] = None


class Lineup(LineupBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    lineup_songs: List[LineupSong] = []

    class Config:
        from_attributes = True

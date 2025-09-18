from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..core.database import get_db
from ..models.lineup import Lineup as LineupModel, LineupSong as LineupSongModel
from ..models.song import Song as SongModel
from ..schemas.lineup import Lineup as LineupSchema, LineupCreate, LineupUpdate, LineupSong as LineupSongSchema, LineupSongCreate
from .dependencies import get_current_active_user

router = APIRouter(prefix="/lineups", tags=["lineups"]) 


@router.get("/", response_model=List[LineupSchema])
def list_lineups(db: Session = Depends(get_db), limit: int = 100, skip: int = 0):
    return db.query(LineupModel).order_by(LineupModel.created_at.desc()).offset(skip).limit(limit).all()


@router.get("/{lineup_id}", response_model=LineupSchema)
def get_lineup(lineup_id: int, db: Session = Depends(get_db)):
    lineup = db.query(LineupModel).filter(LineupModel.id == lineup_id).first()
    if not lineup:
        raise HTTPException(status_code=404, detail="Lineup not found")
    return lineup


@router.post("/", response_model=LineupSchema)
def create_lineup(lineup_in: LineupCreate, db: Session = Depends(get_db), user=Depends(get_current_active_user)):
    lineup = LineupModel(
        name=lineup_in.name,
        description=lineup_in.description,
        service_date=lineup_in.service_date,
        service_type=lineup_in.service_type,
        is_active=True,
    )
    db.add(lineup)
    db.commit()
    db.refresh(lineup)

    # Attach songs if provided
    for idx, song_id in enumerate(lineup_in.song_ids or []):
        song = db.query(SongModel).filter(SongModel.id == song_id).first()
        if song:
            ls = LineupSongModel(lineup_id=lineup.id, song_id=song.id, order_index=idx + 1)
            db.add(ls)
    db.commit()
    db.refresh(lineup)
    return lineup


@router.put("/{lineup_id}", response_model=LineupSchema)
def update_lineup(lineup_id: int, lineup_in: LineupUpdate, db: Session = Depends(get_db), user=Depends(get_current_active_user)):
    lineup = db.query(LineupModel).filter(LineupModel.id == lineup_id).first()
    if not lineup:
        raise HTTPException(status_code=404, detail="Lineup not found")
    for field, value in lineup_in.model_dump(exclude_unset=True).items():
        setattr(lineup, field, value)
    db.commit()
    db.refresh(lineup)
    return lineup


@router.post("/{lineup_id}/songs", response_model=LineupSchema)
def add_song_to_lineup(lineup_id: int, item: LineupSongCreate, db: Session = Depends(get_db), user=Depends(get_current_active_user)):
    lineup = db.query(LineupModel).filter(LineupModel.id == lineup_id).first()
    if not lineup:
        raise HTTPException(status_code=404, detail="Lineup not found")

    song = db.query(SongModel).filter(SongModel.id == item.song_id).first()
    if not song:
        raise HTTPException(status_code=404, detail="Song not found")

    ls = LineupSongModel(
        lineup_id=lineup.id,
        song_id=item.song_id,
        order_index=item.order_index,
        notes=item.notes,
        key_override=item.key_override,
    )
    db.add(ls)
    db.commit()
    db.refresh(lineup)
    return lineup


@router.delete("/{lineup_id}/songs/{lineup_song_id}", response_model=LineupSchema)
def remove_song_from_lineup(lineup_id: int, lineup_song_id: int, db: Session = Depends(get_db), user=Depends(get_current_active_user)):
    ls = db.query(LineupSongModel).filter(LineupSongModel.id == lineup_song_id, LineupSongModel.lineup_id == lineup_id).first()
    if not ls:
        raise HTTPException(status_code=404, detail="Lineup song not found")
    db.delete(ls)
    db.commit()
    lineup = db.query(LineupModel).filter(LineupModel.id == lineup_id).first()
    return lineup


@router.post("/{lineup_id}/reorder", response_model=LineupSchema)
def reorder_songs(lineup_id: int, order: List[int], db: Session = Depends(get_db), user=Depends(get_current_active_user)):
    # order is list of lineup_song_id in desired order
    lineup_songs = db.query(LineupSongModel).filter(LineupSongModel.lineup_id == lineup_id).all()
    if len(order) != len(lineup_songs):
        raise HTTPException(status_code=400, detail="Order length mismatch")
    order_map = {ls_id: idx + 1 for idx, ls_id in enumerate(order)}
    for ls in lineup_songs:
        if ls.id not in order_map:
            raise HTTPException(status_code=400, detail=f"Lineup song id {ls.id} missing in order list")
        ls.order_index = order_map[ls.id]
    db.commit()
    lineup = db.query(LineupModel).filter(LineupModel.id == lineup_id).first()
    return lineup

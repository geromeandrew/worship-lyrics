from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
import os
import tempfile
from ..core.database import get_db
from ..models.lineup import Lineup as LineupModel, LineupSong as LineupSongModel
from ..models.song import Song as SongModel
from ..schemas.lineup import Lineup as LineupSchema, LineupCreate, LineupUpdate, LineupSong as LineupSongSchema, LineupSongCreate
from .dependencies import get_current_active_user
from ..services.powerpoint_merger import PowerPointMergerService
from ..services.google_drive import GoogleDriveService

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
def create_lineup(lineup_in: LineupCreate, db: Session = Depends(get_db)):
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
def update_lineup(lineup_id: int, lineup_in: LineupUpdate, db: Session = Depends(get_db)):
    lineup = db.query(LineupModel).filter(LineupModel.id == lineup_id).first()
    if not lineup:
        raise HTTPException(status_code=404, detail="Lineup not found")
    for field, value in lineup_in.model_dump(exclude_unset=True).items():
        setattr(lineup, field, value)
    db.commit()
    db.refresh(lineup)
    return lineup


@router.post("/{lineup_id}/songs", response_model=LineupSchema)
def add_song_to_lineup(lineup_id: int, item: LineupSongCreate, db: Session = Depends(get_db)):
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
def remove_song_from_lineup(lineup_id: int, lineup_song_id: int, db: Session = Depends(get_db)):
    ls = db.query(LineupSongModel).filter(LineupSongModel.id == lineup_song_id, LineupSongModel.lineup_id == lineup_id).first()
    if not ls:
        raise HTTPException(status_code=404, detail="Lineup song not found")
    db.delete(ls)
    db.commit()
    lineup = db.query(LineupModel).filter(LineupModel.id == lineup_id).first()
    return lineup


@router.post("/{lineup_id}/reorder", response_model=LineupSchema)
def reorder_songs(lineup_id: int, order: List[int], db: Session = Depends(get_db)):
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


# PowerPoint Generation Endpoints

@router.post("/{lineup_id}/generate-powerpoint")
def generate_lineup_powerpoint(
    lineup_id: int,
    background_tasks: BackgroundTasks,
    upload_to_drive: bool = True,
    db: Session = Depends(get_db),
):
    """
    Generate a merged PowerPoint presentation from the lineup's songs.
    Optionally uploads to Google Drive and updates the lineup record.
    """
    try:
        # Get lineup with songs
        lineup = db.query(LineupModel).filter(LineupModel.id == lineup_id).first()
        if not lineup:
            raise HTTPException(status_code=404, detail="Lineup not found")
        
        # Check if lineup has songs
        if not lineup.lineup_songs:
            raise HTTPException(status_code=400, detail="Lineup has no songs")
        
        # Create PowerPoint merger service
        merger_service = PowerPointMergerService()
        
        # Generate the presentation
        output_path = merger_service.create_lineup_presentation(lineup)
        
        # Upload to Google Drive if requested
        drive_file = None
        if upload_to_drive:
            drive_file = merger_service.upload_to_drive(output_path, lineup)
            
            if drive_file:
                # Update lineup with Google Drive file info
                lineup.google_drive_file_id = drive_file['id']
                lineup.google_drive_file_name = drive_file['name']
                db.commit()
                db.refresh(lineup)
        
        # Return file info and download link
        file_size = os.path.getsize(output_path) if os.path.exists(output_path) else 0
        
        return {
            "message": "PowerPoint presentation generated successfully",
            "lineup_id": lineup_id,
            "local_file_path": output_path,
            "file_size": file_size,
            "google_drive_file": drive_file,
            "download_url": f"/lineups/{lineup_id}/download-powerpoint"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate PowerPoint: {str(e)}")


@router.get("/{lineup_id}/download-powerpoint")
def download_lineup_powerpoint(lineup_id: int, db: Session = Depends(get_db)):
    """
    Download the generated PowerPoint presentation for a lineup.
    """
    try:
        # Get lineup
        lineup = db.query(LineupModel).filter(LineupModel.id == lineup_id).first()
        if not lineup:
            raise HTTPException(status_code=404, detail="Lineup not found")
        
        # Check if lineup has songs
        if not lineup.lineup_songs:
            raise HTTPException(status_code=400, detail="Lineup has no songs")
        
        # Generate presentation on-demand
        merger_service = PowerPointMergerService()
        output_path = merger_service.create_lineup_presentation(lineup)
        
        if not os.path.exists(output_path):
            raise HTTPException(status_code=500, detail="Failed to generate PowerPoint file")
        
        # Generate safe filename
        safe_name = merger_service._sanitize_filename(lineup.name)
        filename = f"{safe_name}.pptx"
        
        # Return file response
        return FileResponse(
            path=output_path,
            filename=filename,
            media_type="application/vnd.openxmlformats-officedocument.presentationml.presentation"
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to download PowerPoint: {str(e)}")


@router.get("/{lineup_id}/powerpoint-status")
def get_powerpoint_status(lineup_id: int, db: Session = Depends(get_db)):
    """
    Get the status of PowerPoint generation for a lineup.
    """
    try:
        lineup = db.query(LineupModel).filter(LineupModel.id == lineup_id).first()
        if not lineup:
            raise HTTPException(status_code=404, detail="Lineup not found")
        
        song_count = len(lineup.lineup_songs)
        songs_with_powerpoint = sum(1 for ls in lineup.lineup_songs if ls.song.google_drive_file_id)
        
        return {
            "lineup_id": lineup_id,
            "lineup_name": lineup.name,
            "total_songs": song_count,
            "songs_with_powerpoint": songs_with_powerpoint,
            "songs_missing_powerpoint": song_count - songs_with_powerpoint,
            "can_generate": song_count > 0 and songs_with_powerpoint > 0,
            "google_drive_file_id": lineup.google_drive_file_id,
            "google_drive_file_name": lineup.google_drive_file_name,
            "has_generated_file": lineup.google_drive_file_id is not None
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get PowerPoint status: {str(e)}")


@router.delete("/{lineup_id}")
def delete_lineup(lineup_id: int, db: Session = Depends(get_db)):
    """
    Delete a lineup and optionally its Google Drive file.
    """
    try:
        lineup = db.query(LineupModel).filter(LineupModel.id == lineup_id).first()
        if not lineup:
            raise HTTPException(status_code=404, detail="Lineup not found")
        
        # Note: We don't delete the Google Drive file to preserve data
        # In production, you might want to add an option for this
        
        db.delete(lineup)
        db.commit()
        
        return {"message": "Lineup deleted successfully"}
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to delete lineup: {str(e)}")


# Utility endpoint to get all songs for lineup creation
@router.get("/songs/available", response_model=List[dict])
def get_available_songs(db: Session = Depends(get_db)):
    """
    Get all available songs for creating lineups.
    """
    try:
        songs = db.query(SongModel).filter(SongModel.is_active == True).order_by(SongModel.title.asc()).all()
        
        return [
            {
                "id": song.id,
                "title": song.title,
                "artist": song.artist,
                "key": song.key,
                "tempo": song.tempo,
                "genre": song.genre,
                "has_powerpoint": song.google_drive_file_id is not None,
                "google_drive_file_name": song.google_drive_file_name
            }
            for song in songs
        ]
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get available songs: {str(e)}")

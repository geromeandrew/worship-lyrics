import os
import tempfile
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from ..core.database import get_db
from ..models.lineup import Lineup as LineupModel, LineupSong as LineupSongModel
from ..models.song import Song as SongModel
from ..services.google_drive import GoogleDriveService
from ..services.powerpoint import PowerPointService
from .dependencies import get_current_active_user

router = APIRouter(prefix="/export", tags=["export"]) 


@router.get("/lineup/{lineup_id}/pptx")
def export_lineup_pptx(lineup_id: int, db: Session = Depends(get_db), user=Depends(get_current_active_user)):
    lineup = db.query(LineupModel).filter(LineupModel.id == lineup_id).first()
    if not lineup:
        raise HTTPException(status_code=404, detail="Lineup not found")

    lineup_songs = (
        db.query(LineupSongModel)
        .filter(LineupSongModel.lineup_id == lineup_id)
        .order_by(LineupSongModel.order_index.asc())
        .all()
    )
    if not lineup_songs:
        raise HTTPException(status_code=400, detail="Lineup has no songs")

    song_ids = [ls.song_id for ls in lineup_songs]
    songs = db.query(SongModel).filter(SongModel.id.in_(song_ids)).all()

    # Validate all songs have a Drive file
    missing = [s.title for s in songs if not s.google_drive_file_id]
    if missing:
        raise HTTPException(status_code=400, detail=f"Songs missing PowerPoint: {', '.join(missing)}")

    # Download each PPTX to temp folder
    tmp_dir = tempfile.mkdtemp(prefix="worship_export_")
    drive = GoogleDriveService()
    pptx_paths: List[str] = []
    for s in songs:
        dest = os.path.join(tmp_dir, f"{s.id}_{s.title}.pptx")
        drive.download_file(s.google_drive_file_id, dest)
        pptx_paths.append(dest)

    # Merge
    output_path = os.path.join(tmp_dir, f"{lineup.name or 'lineup'}.pptx")
    PowerPointService.merge_pptx(pptx_paths, output_path)

    filename = os.path.basename(output_path)
    return FileResponse(
        output_path,
        media_type='application/vnd.openxmlformats-officedocument.presentationml.presentation',
        filename=filename,
    )

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File
from sqlalchemy.orm import Session
from ..core.database import get_db
from ..models.song import Song as SongModel
from ..schemas.song import Song as SongSchema, SongCreate, SongUpdate
from .dependencies import get_current_active_user
from ..services.google_drive import GoogleDriveService

router = APIRouter(prefix="/songs", tags=["songs"]) 


@router.get("/", response_model=List[SongSchema])
def list_songs(
    db: Session = Depends(get_db),
    q: Optional[str] = Query(default=None, description="Search query"),
    limit: int = 100,
    skip: int = 0,
):
    query = db.query(SongModel)
    if q:
        pattern = f"%{q}%"
        query = query.filter(
            (SongModel.title.ilike(pattern)) |
            (SongModel.artist.ilike(pattern)) |
            (SongModel.tags.ilike(pattern))
        )
    return query.order_by(SongModel.title.asc()).offset(skip).limit(limit).all()


@router.get("/{song_id}", response_model=SongSchema)
def get_song(song_id: int, db: Session = Depends(get_db)):
    song = db.query(SongModel).filter(SongModel.id == song_id).first()
    if not song:
        raise HTTPException(status_code=404, detail="Song not found")
    return song


@router.post("/", response_model=SongSchema)
def create_song(song_in: SongCreate, db: Session = Depends(get_db), user=Depends(get_current_active_user)):
    song = SongModel(**song_in.model_dump())
    db.add(song)
    db.commit()
    db.refresh(song)
    return song


@router.put("/{song_id}", response_model=SongSchema)
def update_song(song_id: int, song_in: SongUpdate, db: Session = Depends(get_db), user=Depends(get_current_active_user)):
    song = db.query(SongModel).filter(SongModel.id == song_id).first()
    if not song:
        raise HTTPException(status_code=404, detail="Song not found")
    for field, value in song_in.model_dump(exclude_unset=True).items():
        setattr(song, field, value)
    db.commit()
    db.refresh(song)
    return song


@router.delete("/{song_id}")
def delete_song(song_id: int, db: Session = Depends(get_db), user=Depends(get_current_active_user)):
    song = db.query(SongModel).filter(SongModel.id == song_id).first()
    if not song:
        raise HTTPException(status_code=404, detail="Song not found")
    db.delete(song)
    db.commit()
    return {"ok": True}


@router.post("/{song_id}/upload-pptx", response_model=SongSchema)
def upload_song_pptx(
    song_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    user=Depends(get_current_active_user),
):
    song = db.query(SongModel).filter(SongModel.id == song_id).first()
    if not song:
        raise HTTPException(status_code=404, detail="Song not found")
    if file.content_type not in [
        "application/vnd.openxmlformats-officedocument.presentationml.presentation",
        "application/vnd.ms-powerpoint"
    ]:
        raise HTTPException(status_code=400, detail="Invalid file type. Please upload a PPTX file.")

    # Save to temp and upload to Drive
    import tempfile, os
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pptx") as tmp:
        content = file.file.read()
        tmp.write(content)
        tmp_path = tmp.name
    drive = GoogleDriveService()
    uploaded = drive.upload_pptx(tmp_path, name=file.filename)
    try:
        os.remove(tmp_path)
    except Exception:
        pass

    song.google_drive_file_id = uploaded.get("id")
    song.google_drive_file_name = uploaded.get("name")
    db.commit()
    db.refresh(song)
    return song

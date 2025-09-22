from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File, BackgroundTasks
from sqlalchemy.orm import Session
from ..core.database import get_db
from ..models.song import Song as SongModel
from ..schemas.song import Song as SongSchema, SongCreate, SongUpdate
from .dependencies import get_current_active_user
from ..services.google_drive import GoogleDriveService
from ..services.song_sync import SongSyncService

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
def create_song(song_in: SongCreate, db: Session = Depends(get_db)):
    song = SongModel(**song_in.model_dump())
    db.add(song)
    db.commit()
    db.refresh(song)
    return song


@router.put("/{song_id}", response_model=SongSchema)
def update_song(song_id: int, song_in: SongUpdate, db: Session = Depends(get_db)):
    song = db.query(SongModel).filter(SongModel.id == song_id).first()
    if not song:
        raise HTTPException(status_code=404, detail="Song not found")
    for field, value in song_in.model_dump(exclude_unset=True).items():
        setattr(song, field, value)
    db.commit()
    db.refresh(song)
    return song


@router.delete("/{song_id}")
def delete_song(song_id: int, db: Session = Depends(get_db)):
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


# Google Drive Sync Endpoints

@router.post("/sync/all")
def sync_all_songs_from_drive(
    background_tasks: BackgroundTasks,
    include_subfolders: bool = Query(default=True, description="Include files from subfolders"),
    force_update: bool = Query(default=False, description="Force update existing songs"),
    run_in_background: bool = Query(default=False, description="Run sync in background"),
    db: Session = Depends(get_db),
):
    """
    Synchronize all PowerPoint files from Google Drive with the database.
    This is the main endpoint for fetching all songs from Google Drive.
    """
    try:
        sync_service = SongSyncService(db)
        
        if run_in_background:
            # Run sync in background for large operations
            background_tasks.add_task(
                _background_sync_all,
                db,
                include_subfolders,
                force_update
            )
            return {
                "message": "Sync started in background",
                "status": "running",
                "check_status_at": "/songs/sync/status"
            }
        else:
            # Run sync synchronously
            result = sync_service.sync_all_songs(
                include_subfolders=include_subfolders,
                force_update=force_update
            )
            return {
                "message": "Sync completed successfully",
                "status": "completed",
                "results": result
            }
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Sync failed: {str(e)}")


@router.post("/sync/files")
def sync_specific_files(
    file_ids: List[str],
    force_update: bool = Query(default=False, description="Force update existing songs"),
    db: Session = Depends(get_db),
):
    """
    Synchronize specific PowerPoint files by their Google Drive file IDs.
    """
    try:
        if not file_ids:
            raise HTTPException(status_code=400, detail="No file IDs provided")
        
        sync_service = SongSyncService(db)
        result = sync_service.sync_specific_files(file_ids, force_update=force_update)
        
        return {
            "message": "File sync completed",
            "status": "completed",
            "results": result
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"File sync failed: {str(e)}")


@router.get("/sync/status")
def get_sync_status(db: Session = Depends(get_db)):
    """
    Get current synchronization status and statistics.
    Shows database stats, Google Drive folder info, and sync health.
    """
    try:
        sync_service = SongSyncService(db)
        status = sync_service.get_sync_status()
        return status
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get sync status: {str(e)}")


@router.get("/drive/files")
def list_drive_files(
    include_subfolders: bool = Query(default=True, description="Include files from subfolders"),
    db: Session = Depends(get_db),
):
    """
    List all PowerPoint files available in Google Drive without syncing.
    Useful for previewing what would be synced.
    """
    try:
        drive_service = GoogleDriveService()
        files = drive_service.get_all_pptx_files(include_subfolders=include_subfolders)
        
        # Enhance with database sync status
        sync_service = SongSyncService(db)
        for file in files:
            existing_song = db.query(SongModel).filter(
                SongModel.google_drive_file_id == file['id']
            ).first()
            file['synced_to_database'] = existing_song is not None
            if existing_song:
                file['database_song_id'] = existing_song.id
                file['database_song_title'] = existing_song.title
        
        return {
            "total_files": len(files),
            "files": files,
            "folder_info": drive_service.get_folder_info()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to list Drive files: {str(e)}")


@router.get("/drive/folder-info")
def get_drive_folder_info():
    """
    Get information about the configured Google Drive folder.
    """
    try:
        drive_service = GoogleDriveService()
        folder_info = drive_service.get_folder_info()
        
        if not folder_info:
            raise HTTPException(status_code=404, detail="Google Drive folder not configured or not accessible")
        
        return folder_info
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get folder info: {str(e)}")


@router.post("/sync/cleanup-orphaned")
def cleanup_orphaned_songs(
    db: Session = Depends(get_db),
):
    """
    Clean up songs that no longer exist in Google Drive.
    Marks them as inactive instead of deleting to preserve data.
    """
    try:
        sync_service = SongSyncService(db)
        drive_service = GoogleDriveService()
        
        # Get current files from Drive
        current_files = drive_service.get_all_pptx_files(include_subfolders=True)
        
        # Clean up orphaned songs
        orphaned_count = sync_service._cleanup_orphaned_songs(current_files)
        
        return {
            "message": f"Cleanup completed. {orphaned_count} orphaned songs marked as inactive.",
            "orphaned_count": orphaned_count
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Cleanup failed: {str(e)}")


# Background task function
def _background_sync_all(db: Session, include_subfolders: bool, force_update: bool):
    """Background task for syncing all songs."""
    try:
        sync_service = SongSyncService(db)
        result = sync_service.sync_all_songs(
            include_subfolders=include_subfolders,
            force_update=force_update
        )
        # In a production environment, you might want to store this result
        # in a cache or database for later retrieval
        print(f"Background sync completed: {result}")
        
    except Exception as e:
        print(f"Background sync failed: {str(e)}")
        # In production, you'd want proper error handling and notification

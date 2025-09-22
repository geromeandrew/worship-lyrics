"""
Song synchronization service for Google Drive PowerPoint files.
Handles fetching, syncing, and managing song data between Google Drive and database.
"""

import logging
from typing import List, Dict, Optional, Tuple
from datetime import datetime, timezone
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_

from .google_drive import GoogleDriveService
from ..models.song import Song as SongModel
from ..schemas.song import SongCreate, SongUpdate
from ..core.database import get_db


class SongSyncService:
    """Service for synchronizing songs between Google Drive and database."""
    
    def __init__(self, db: Session, drive_service: Optional[GoogleDriveService] = None):
        self.db = db
        self.drive_service = drive_service or GoogleDriveService()
        self.logger = logging.getLogger(__name__)
    
    def sync_all_songs(self, include_subfolders: bool = True, force_update: bool = False) -> Dict:
        """
        Synchronize all PowerPoint files from Google Drive with the database.
        
        Args:
            include_subfolders: Whether to search recursively in subfolders
            force_update: Whether to update existing songs even if not modified
            
        Returns:
            Dictionary with sync statistics and results
        """
        try:
            self.logger.info("Starting song synchronization from Google Drive")
            
            # Fetch all PowerPoint files from Google Drive
            drive_files = self.drive_service.get_all_pptx_files(include_subfolders=include_subfolders)
            
            stats = {
                'total_drive_files': len(drive_files),
                'new_songs': 0,
                'updated_songs': 0,
                'unchanged_songs': 0,
                'errors': 0,
                'error_details': [],
                'sync_timestamp': datetime.now(timezone.utc).isoformat()
            }
            
            # Process each file
            for drive_file in drive_files:
                try:
                    result = self._sync_single_file(drive_file, force_update)
                    stats[result] += 1
                    
                except Exception as e:
                    stats['errors'] += 1
                    error_msg = f"Error syncing file {drive_file.get('name', 'Unknown')}: {str(e)}"
                    stats['error_details'].append(error_msg)
                    self.logger.error(error_msg)
            
            # Clean up orphaned songs (files that no longer exist in Drive)
            orphaned_count = self._cleanup_orphaned_songs(drive_files)
            stats['orphaned_cleaned'] = orphaned_count
            
            self.logger.info(f"Sync completed: {stats}")
            return stats
            
        except Exception as e:
            self.logger.error(f"Failed to sync songs: {str(e)}")
            raise Exception(f"Song synchronization failed: {str(e)}")
    
    def _sync_single_file(self, drive_file: Dict, force_update: bool = False) -> str:
        """
        Sync a single PowerPoint file with the database.
        
        Returns:
            String indicating the action taken: 'new_songs', 'updated_songs', or 'unchanged_songs'
        """
        file_id = drive_file['id']
        file_name = drive_file['name']
        
        # Check if song already exists in database
        existing_song = self.db.query(SongModel).filter(
            SongModel.google_drive_file_id == file_id
        ).first()
        
        if existing_song:
            return self._update_existing_song(existing_song, drive_file, force_update)
        else:
            return self._create_new_song(drive_file)
    
    def _create_new_song(self, drive_file: Dict) -> str:
        """Create a new song from a Google Drive file."""
        try:
            # Extract song title from filename (remove .pptx extension)
            title = drive_file['name']
            if title.lower().endswith('.pptx') or title.lower().endswith('.ppt'):
                title = title.rsplit('.', 1)[0]
            
            # Create new song record
            song_data = {
                'title': title,
                'google_drive_file_id': drive_file['id'],
                'google_drive_file_name': drive_file['name'],
                'notes': f"Synced from Google Drive on {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}",
                'is_active': True
            }
            
            # Try to extract additional metadata from description or filename
            if drive_file.get('description'):
                song_data['notes'] += f"\nDescription: {drive_file['description']}"
            
            new_song = SongModel(**song_data)
            self.db.add(new_song)
            self.db.commit()
            self.db.refresh(new_song)
            
            self.logger.info(f"Created new song: {title} (ID: {new_song.id})")
            return 'new_songs'
            
        except Exception as e:
            self.db.rollback()
            raise Exception(f"Failed to create song from file {drive_file['name']}: {str(e)}")
    
    def _update_existing_song(self, existing_song: SongModel, drive_file: Dict, force_update: bool) -> str:
        """Update an existing song with new metadata from Google Drive."""
        try:
            # Check if file was modified since last sync
            drive_modified = self._parse_drive_timestamp(drive_file.get('modifiedTime'))
            db_updated = existing_song.updated_at
            
            needs_update = force_update or (
                drive_modified and db_updated and drive_modified > db_updated.replace(tzinfo=timezone.utc)
            )
            
            if not needs_update:
                return 'unchanged_songs'
            
            # Update song metadata
            updates = {}
            
            # Update filename if changed
            if existing_song.google_drive_file_name != drive_file['name']:
                updates['google_drive_file_name'] = drive_file['name']
                
                # Update title if it was auto-generated from filename
                new_title = drive_file['name']
                if new_title.lower().endswith('.pptx') or new_title.lower().endswith('.ppt'):
                    new_title = new_title.rsplit('.', 1)[0]
                
                # Only update title if it matches the old filename pattern
                old_title_from_filename = existing_song.google_drive_file_name
                if old_title_from_filename and old_title_from_filename.lower().endswith(('.pptx', '.ppt')):
                    old_title_from_filename = old_title_from_filename.rsplit('.', 1)[0]
                    if existing_song.title == old_title_from_filename:
                        updates['title'] = new_title
            
            # Update notes with sync information
            sync_note = f"Last synced from Google Drive on {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}"
            if drive_file.get('description'):
                sync_note += f"\nDescription: {drive_file['description']}"
            
            if existing_song.notes:
                # Replace or append sync information
                notes_lines = existing_song.notes.split('\n')
                # Remove old sync notes
                notes_lines = [line for line in notes_lines if not line.startswith('Last synced from Google Drive')]
                notes_lines.append(sync_note)
                updates['notes'] = '\n'.join(notes_lines)
            else:
                updates['notes'] = sync_note
            
            # Apply updates
            if updates:
                for field, value in updates.items():
                    setattr(existing_song, field, value)
                
                self.db.commit()
                self.db.refresh(existing_song)
                
                self.logger.info(f"Updated song: {existing_song.title} (ID: {existing_song.id})")
                return 'updated_songs'
            
            return 'unchanged_songs'
            
        except Exception as e:
            self.db.rollback()
            raise Exception(f"Failed to update song {existing_song.title}: {str(e)}")
    
    def _cleanup_orphaned_songs(self, current_drive_files: List[Dict]) -> int:
        """Remove songs that no longer exist in Google Drive."""
        try:
            current_file_ids = {file['id'] for file in current_drive_files}
            
            # Find songs with Google Drive file IDs that are no longer in Drive
            orphaned_songs = self.db.query(SongModel).filter(
                and_(
                    SongModel.google_drive_file_id.isnot(None),
                    ~SongModel.google_drive_file_id.in_(current_file_ids)
                )
            ).all()
            
            orphaned_count = 0
            for song in orphaned_songs:
                # Verify the file really doesn't exist in Drive
                if not self.drive_service.check_file_exists(song.google_drive_file_id):
                    # Mark as inactive instead of deleting to preserve data
                    song.is_active = False
                    song.notes = (song.notes or '') + f"\nFile removed from Google Drive on {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}"
                    orphaned_count += 1
                    self.logger.info(f"Marked orphaned song as inactive: {song.title} (ID: {song.id})")
            
            if orphaned_count > 0:
                self.db.commit()
            
            return orphaned_count
            
        except Exception as e:
            self.db.rollback()
            self.logger.error(f"Error cleaning up orphaned songs: {str(e)}")
            return 0
    
    def _parse_drive_timestamp(self, timestamp_str: Optional[str]) -> Optional[datetime]:
        """Parse Google Drive timestamp string to datetime object."""
        if not timestamp_str:
            return None
        
        try:
            # Google Drive timestamps are in RFC 3339 format
            return datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))
        except (ValueError, AttributeError):
            return None
    
    def get_sync_status(self) -> Dict:
        """Get current synchronization status and statistics."""
        try:
            total_songs = self.db.query(SongModel).count()
            active_songs = self.db.query(SongModel).filter(SongModel.is_active == True).count()
            synced_songs = self.db.query(SongModel).filter(
                SongModel.google_drive_file_id.isnot(None)
            ).count()
            
            # Get folder info from Google Drive
            folder_info = self.drive_service.get_folder_info()
            
            return {
                'database_stats': {
                    'total_songs': total_songs,
                    'active_songs': active_songs,
                    'synced_songs': synced_songs,
                    'unsynced_songs': total_songs - synced_songs
                },
                'google_drive_folder': folder_info,
                'last_check': datetime.now(timezone.utc).isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Error getting sync status: {str(e)}")
            return {
                'error': str(e),
                'last_check': datetime.now(timezone.utc).isoformat()
            }
    
    def sync_specific_files(self, file_ids: List[str], force_update: bool = False) -> Dict:
        """
        Sync specific files by their Google Drive file IDs.
        
        Args:
            file_ids: List of Google Drive file IDs to sync
            force_update: Whether to update existing songs even if not modified
            
        Returns:
            Dictionary with sync results
        """
        try:
            stats = {
                'requested_files': len(file_ids),
                'new_songs': 0,
                'updated_songs': 0,
                'unchanged_songs': 0,
                'errors': 0,
                'error_details': [],
                'sync_timestamp': datetime.now(timezone.utc).isoformat()
            }
            
            # Get metadata for all requested files
            file_metadata = self.drive_service.batch_get_file_metadata(file_ids)
            
            for file_id, metadata in file_metadata.items():
                try:
                    if metadata is None:
                        stats['errors'] += 1
                        stats['error_details'].append(f"File {file_id} not found or inaccessible")
                        continue
                    
                    # Check if it's a PowerPoint file
                    if metadata['mimeType'] not in [
                        'application/vnd.openxmlformats-officedocument.presentationml.presentation',
                        'application/vnd.ms-powerpoint'
                    ]:
                        stats['errors'] += 1
                        stats['error_details'].append(f"File {file_id} is not a PowerPoint file")
                        continue
                    
                    result = self._sync_single_file(metadata, force_update)
                    stats[result] += 1
                    
                except Exception as e:
                    stats['errors'] += 1
                    error_msg = f"Error syncing file {file_id}: {str(e)}"
                    stats['error_details'].append(error_msg)
                    self.logger.error(error_msg)
            
            return stats
            
        except Exception as e:
            self.logger.error(f"Failed to sync specific files: {str(e)}")
            raise Exception(f"Specific file synchronization failed: {str(e)}")

from __future__ import annotations
import io
import os
import logging
from typing import Optional, List, Dict, Tuple
from datetime import datetime
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload, MediaFileUpload
from googleapiclient.errors import HttpError
from ..core.config import settings

SCOPES = ["https://www.googleapis.com/auth/drive"]


class GoogleDriveService:
    def __init__(self, credentials_file: Optional[str] = None, folder_id: Optional[str] = None):
        self.credentials_file = credentials_file or settings.google_drive_credentials_file
        self.folder_id = folder_id or settings.google_drive_folder_id
        if not self.credentials_file or not os.path.exists(self.credentials_file):
            raise FileNotFoundError("Google Drive credentials file not found. Configure GOOGLE_DRIVE_CREDENTIALS_FILE in .env")
        creds = service_account.Credentials.from_service_account_file(self.credentials_file, scopes=SCOPES)
        self.service = build('drive', 'v3', credentials=creds)

    def upload_pptx(self, local_path: str, name: Optional[str] = None, folder_id: Optional[str] = None) -> Dict:
        file_name = name or os.path.basename(local_path)
        file_metadata = {
            'name': file_name,
            'mimeType': 'application/vnd.openxmlformats-officedocument.presentationml.presentation'
        }
        target_folder = folder_id or self.folder_id
        if target_folder:
            file_metadata['parents'] = [target_folder]
        media = MediaFileUpload(local_path, mimetype='application/vnd.openxmlformats-officedocument.presentationml.presentation')
        created = self.service.files().create(body=file_metadata, media_body=media, fields='id, name, mimeType, parents').execute()
        return created

    def get_file_metadata(self, file_id: str, fields: str = 'id, name, mimeType, size, modifiedTime') -> Dict:
        return self.service.files().get(fileId=file_id, fields=fields).execute()

    def download_file(self, file_id: str, destination_path: str) -> str:
        request = self.service.files().get_media(fileId=file_id)
        fh = io.FileIO(destination_path, 'wb')
        downloader = MediaIoBaseDownload(fh, request)
        done = False
        while done is False:
            status, done = downloader.next_chunk()
        fh.close()
        return destination_path

    def list_pptx_in_folder(self, folder_id: Optional[str] = None) -> List[Dict]:
        """List PowerPoint files in a specific folder with basic metadata."""
        folder = folder_id or self.folder_id
        query = f"'{folder}' in parents and mimeType='application/vnd.openxmlformats-officedocument.presentationml.presentation' and trashed=false"
        results = self.service.files().list(q=query, pageSize=1000, fields="files(id, name)").execute()
        return results.get('files', [])

    def get_all_pptx_files(self, folder_id: Optional[str] = None, include_subfolders: bool = True) -> List[Dict]:
        """
        Fetch all PowerPoint files from Google Drive with comprehensive metadata.
        
        Args:
            folder_id: Specific folder to search in (defaults to configured folder)
            include_subfolders: Whether to search recursively in subfolders
            
        Returns:
            List of dictionaries containing file metadata
        """
        try:
            files = []
            folder = folder_id or self.folder_id
            
            if include_subfolders:
                # Get all folders first, then search each one
                folders_to_search = [folder] if folder else []
                if folder:
                    folders_to_search.extend(self._get_all_subfolders(folder))
                
                for search_folder in folders_to_search:
                    folder_files = self._get_pptx_files_in_folder(search_folder)
                    files.extend(folder_files)
            else:
                files = self._get_pptx_files_in_folder(folder)
            
            # Remove duplicates based on file ID
            seen_ids = set()
            unique_files = []
            for file in files:
                if file['id'] not in seen_ids:
                    seen_ids.add(file['id'])
                    unique_files.append(file)
            
            logging.info(f"Found {len(unique_files)} PowerPoint files in Google Drive")
            return unique_files
            
        except HttpError as error:
            logging.error(f"An error occurred while fetching PowerPoint files: {error}")
            raise Exception(f"Failed to fetch PowerPoint files from Google Drive: {error}")
        except Exception as error:
            logging.error(f"Unexpected error while fetching PowerPoint files: {error}")
            raise

    def _get_all_subfolders(self, parent_folder_id: str) -> List[str]:
        """Recursively get all subfolder IDs."""
        try:
            subfolders = []
            query = f"'{parent_folder_id}' in parents and mimeType='application/vnd.google-apps.folder' and trashed=false"
            
            page_token = None
            while True:
                results = self.service.files().list(
                    q=query,
                    pageSize=1000,
                    fields="nextPageToken, files(id, name)",
                    pageToken=page_token
                ).execute()
                
                folders = results.get('files', [])
                for folder in folders:
                    subfolders.append(folder['id'])
                    # Recursively get subfolders of this folder
                    subfolders.extend(self._get_all_subfolders(folder['id']))
                
                page_token = results.get('nextPageToken')
                if not page_token:
                    break
            
            return subfolders
            
        except HttpError as error:
            logging.error(f"Error fetching subfolders: {error}")
            return []

    def _get_pptx_files_in_folder(self, folder_id: str) -> List[Dict]:
        """Get PowerPoint files from a specific folder with detailed metadata."""
        try:
            files = []
            # Query for PowerPoint files with comprehensive metadata
            query = f"'{folder_id}' in parents and (mimeType='application/vnd.openxmlformats-officedocument.presentationml.presentation' or mimeType='application/vnd.ms-powerpoint') and trashed=false"
            
            page_token = None
            while True:
                results = self.service.files().list(
                    q=query,
                    pageSize=1000,
                    fields="nextPageToken, files(id, name, mimeType, size, modifiedTime, createdTime, parents, webViewLink, thumbnailLink, description)",
                    pageToken=page_token
                ).execute()
                
                batch_files = results.get('files', [])
                for file in batch_files:
                    # Enhance file metadata
                    enhanced_file = {
                        'id': file['id'],
                        'name': file['name'],
                        'mimeType': file['mimeType'],
                        'size': int(file.get('size', 0)),
                        'modifiedTime': file.get('modifiedTime'),
                        'createdTime': file.get('createdTime'),
                        'parents': file.get('parents', []),
                        'webViewLink': file.get('webViewLink'),
                        'thumbnailLink': file.get('thumbnailLink'),
                        'description': file.get('description', ''),
                        'folder_id': folder_id
                    }
                    files.append(enhanced_file)
                
                page_token = results.get('nextPageToken')
                if not page_token:
                    break
            
            return files
            
        except HttpError as error:
            logging.error(f"Error fetching PowerPoint files from folder {folder_id}: {error}")
            return []

    def get_file_detailed_metadata(self, file_id: str) -> Optional[Dict]:
        """Get comprehensive metadata for a specific file."""
        try:
            file_metadata = self.service.files().get(
                fileId=file_id,
                fields='id, name, mimeType, size, modifiedTime, createdTime, parents, webViewLink, thumbnailLink, description, owners, lastModifyingUser'
            ).execute()
            
            return {
                'id': file_metadata['id'],
                'name': file_metadata['name'],
                'mimeType': file_metadata['mimeType'],
                'size': int(file_metadata.get('size', 0)),
                'modifiedTime': file_metadata.get('modifiedTime'),
                'createdTime': file_metadata.get('createdTime'),
                'parents': file_metadata.get('parents', []),
                'webViewLink': file_metadata.get('webViewLink'),
                'thumbnailLink': file_metadata.get('thumbnailLink'),
                'description': file_metadata.get('description', ''),
                'owners': file_metadata.get('owners', []),
                'lastModifyingUser': file_metadata.get('lastModifyingUser', {})
            }
            
        except HttpError as error:
            logging.error(f"Error fetching metadata for file {file_id}: {error}")
            return None

    def batch_get_file_metadata(self, file_ids: List[str]) -> Dict[str, Optional[Dict]]:
        """Get metadata for multiple files in batch for efficiency."""
        try:
            results = {}
            
            # Process in batches of 100 (Google Drive API limit)
            batch_size = 100
            for i in range(0, len(file_ids), batch_size):
                batch_ids = file_ids[i:i + batch_size]
                
                for file_id in batch_ids:
                    try:
                        metadata = self.get_file_detailed_metadata(file_id)
                        results[file_id] = metadata
                    except Exception as e:
                        logging.error(f"Error fetching metadata for file {file_id}: {e}")
                        results[file_id] = None
            
            return results
            
        except Exception as error:
            logging.error(f"Error in batch metadata fetch: {error}")
            return {}

    def check_file_exists(self, file_id: str) -> bool:
        """Check if a file exists and is accessible."""
        try:
            self.service.files().get(fileId=file_id, fields='id').execute()
            return True
        except HttpError:
            return False

    def get_folder_info(self, folder_id: Optional[str] = None) -> Optional[Dict]:
        """Get information about the configured or specified folder."""
        try:
            target_folder = folder_id or self.folder_id
            if not target_folder:
                return None
                
            folder_info = self.service.files().get(
                fileId=target_folder,
                fields='id, name, mimeType, modifiedTime, createdTime, parents, webViewLink'
            ).execute()
            
            return {
                'id': folder_info['id'],
                'name': folder_info['name'],
                'mimeType': folder_info['mimeType'],
                'modifiedTime': folder_info.get('modifiedTime'),
                'createdTime': folder_info.get('createdTime'),
                'parents': folder_info.get('parents', []),
                'webViewLink': folder_info.get('webViewLink')
            }
            
        except HttpError as error:
            logging.error(f"Error fetching folder info: {error}")
            return None

from __future__ import annotations
import io
import os
from typing import Optional, List, Dict
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload, MediaFileUpload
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
        folder = folder_id or self.folder_id
        query = f"'{folder}' in parents and mimeType='application/vnd.openxmlformats-officedocument.presentationml.presentation' and trashed=false"
        results = self.service.files().list(q=query, pageSize=1000, fields="files(id, name)").execute()
        return results.get('files', [])

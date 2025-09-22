# Google Drive PowerPoint Sync Documentation

This document describes the comprehensive Google Drive PowerPoint file synchronization system for the Worship Lyrics application.

## Overview

The sync system automatically fetches all PowerPoint files from your connected Google Drive and synchronizes them with the local database as songs. This provides a seamless way to manage your worship song library stored in Google Drive.

## Features

### 🔄 **Comprehensive Synchronization**
- Fetches all PowerPoint files (.pptx, .ppt) from Google Drive
- Recursive folder scanning with subfolder support
- Intelligent update detection based on file modification timestamps
- Preserves existing song data while adding sync metadata

### 🚀 **Performance & Scalability**
- Background task support for large sync operations
- Batch metadata fetching for efficiency
- Pagination support for large file collections
- Optimized database queries

### 🛡️ **Data Safety**
- Orphaned file cleanup (marks as inactive vs deletion)
- Comprehensive error handling and logging
- Rollback support on sync failures
- Preserves manual song edits

### 📊 **Monitoring & Statistics**
- Detailed sync statistics and reporting
- Real-time sync status monitoring
- Database health checks
- Google Drive folder information

## API Endpoints

### Main Sync Endpoint
```http
POST /songs/sync/all
```
**Description:** Synchronize all PowerPoint files from Google Drive with the database.

**Parameters:**
- `include_subfolders` (bool, default: true) - Include files from subfolders
- `force_update` (bool, default: false) - Force update existing songs
- `run_in_background` (bool, default: false) - Run sync in background

**Response:**
```json
{
  "message": "Sync completed successfully",
  "status": "completed",
  "results": {
    "total_drive_files": 150,
    "new_songs": 25,
    "updated_songs": 10,
    "unchanged_songs": 115,
    "errors": 0,
    "orphaned_cleaned": 2,
    "sync_timestamp": "2024-01-15T10:30:00Z"
  }
}
```

### Specific File Sync
```http
POST /songs/sync/files
```
**Description:** Synchronize specific PowerPoint files by their Google Drive file IDs.

**Body:**
```json
{
  "file_ids": ["1abc123...", "2def456..."],
  "force_update": false
}
```

### Sync Status
```http
GET /songs/sync/status
```
**Description:** Get current synchronization status and statistics.

**Response:**
```json
{
  "database_stats": {
    "total_songs": 150,
    "active_songs": 148,
    "synced_songs": 145,
    "unsynced_songs": 5
  },
  "google_drive_folder": {
    "id": "1folder123...",
    "name": "Worship Songs",
    "webViewLink": "https://drive.google.com/...",
    "modifiedTime": "2024-01-15T09:00:00Z"
  },
  "last_check": "2024-01-15T10:30:00Z"
}
```

### List Drive Files
```http
GET /songs/drive/files
```
**Description:** List all PowerPoint files available in Google Drive without syncing.

**Parameters:**
- `include_subfolders` (bool, default: true) - Include files from subfolders

**Response:**
```json
{
  "total_files": 150,
  "files": [
    {
      "id": "1abc123...",
      "name": "Amazing Grace.pptx",
      "size": 2048576,
      "modifiedTime": "2024-01-15T08:00:00Z",
      "webViewLink": "https://drive.google.com/...",
      "synced_to_database": true,
      "database_song_id": 42,
      "database_song_title": "Amazing Grace"
    }
  ],
  "folder_info": { ... }
}
```

### Folder Information
```http
GET /songs/drive/folder-info
```
**Description:** Get information about the configured Google Drive folder.

### Cleanup Orphaned Songs
```http
POST /songs/sync/cleanup-orphaned
```
**Description:** Clean up songs that no longer exist in Google Drive.

## Configuration

### Environment Variables
Ensure these are set in your `.env` file:

```env
GOOGLE_DRIVE_CREDENTIALS_FILE=/path/to/service-account-key.json
GOOGLE_DRIVE_FOLDER_ID=your_folder_id_here
```

### Google Drive Setup
1. Create a Google Cloud Project
2. Enable the Google Drive API
3. Create a Service Account
4. Download the service account key JSON file
5. Share your Google Drive folder with the service account email
6. Copy the folder ID from the Google Drive URL

## Usage Examples

### Basic Sync
```python
# Sync all files from Google Drive
response = requests.post("/songs/sync/all")
```

### Background Sync for Large Collections
```python
# Start background sync for large operations
response = requests.post("/songs/sync/all?run_in_background=true")

# Check status
status = requests.get("/songs/sync/status")
```

### Preview Before Sync
```python
# List what would be synced without actually syncing
files = requests.get("/songs/drive/files")
print(f"Found {files['total_files']} PowerPoint files")
```

### Sync Specific Files
```python
# Sync only specific files
file_ids = ["1abc123...", "2def456..."]
response = requests.post("/songs/sync/files", json={"file_ids": file_ids})
```

## Database Schema

The sync system uses the existing `Song` model with these key fields:

```sql
CREATE TABLE songs (
    id INTEGER PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    artist VARCHAR(255),
    google_drive_file_id VARCHAR(255),  -- Google Drive file ID
    google_drive_file_name VARCHAR(255), -- Original filename
    notes TEXT,                         -- Includes sync metadata
    is_active BOOLEAN DEFAULT TRUE,     -- False for orphaned files
    created_at TIMESTAMP,
    updated_at TIMESTAMP
);
```

## Sync Logic

### New Files
- Creates new song record with title extracted from filename
- Sets `google_drive_file_id` and `google_drive_file_name`
- Adds sync timestamp to notes

### Existing Files
- Compares Google Drive `modifiedTime` with database `updated_at`
- Updates metadata if file was modified
- Preserves manual edits to song data
- Updates sync timestamp in notes

### Orphaned Files
- Files that exist in database but not in Google Drive
- Marked as `is_active = false` instead of deletion
- Preserves historical data and manual edits

## Error Handling

### Common Errors
- **Google Drive API errors:** Network issues, quota limits, permission errors
- **File access errors:** Files moved, deleted, or permission changed
- **Database errors:** Connection issues, constraint violations

### Error Recovery
- Individual file errors don't stop the entire sync
- Detailed error reporting in sync results
- Automatic retry logic for transient errors
- Rollback support for database operations

## Performance Considerations

### Large Collections
- Use background sync for >100 files
- Batch processing for metadata fetching
- Pagination for API calls
- Database connection pooling

### Optimization Tips
- Run sync during off-peak hours
- Use `force_update=false` for regular syncs
- Monitor sync statistics for performance trends
- Consider incremental syncs for very large collections

## Monitoring & Maintenance

### Regular Tasks
1. **Daily:** Check sync status for errors
2. **Weekly:** Run full sync with cleanup
3. **Monthly:** Review orphaned songs and database health

### Monitoring Endpoints
- `/songs/sync/status` - Overall health check
- `/songs/drive/folder-info` - Google Drive connectivity
- Database logs for detailed error tracking

## Security Considerations

### Service Account Security
- Store credentials file securely
- Limit service account permissions
- Regularly rotate service account keys
- Monitor API usage and quotas

### Data Privacy
- Sync only processes metadata, not file contents
- No sensitive data stored in sync logs
- Audit trail for all sync operations

## Troubleshooting

### Common Issues

**Sync fails with "Folder not found"**
- Check `GOOGLE_DRIVE_FOLDER_ID` configuration
- Verify service account has access to folder
- Ensure folder exists and is not trashed

**Files not syncing**
- Check file permissions in Google Drive
- Verify files are PowerPoint format (.pptx, .ppt)
- Check for special characters in filenames

**Performance issues**
- Use background sync for large collections
- Check Google Drive API quotas
- Monitor database performance during sync

### Debug Mode
Enable detailed logging by setting log level to DEBUG in your application configuration.

## Future Enhancements

### Planned Features
- Real-time sync using Google Drive webhooks
- Selective folder sync configuration
- Advanced file filtering options
- Sync scheduling and automation
- Enhanced metadata extraction from PowerPoint files

### Integration Opportunities
- Automatic lyric extraction from PowerPoint slides
- Integration with presentation software
- Cloud backup and versioning
- Multi-tenant support for different organizations

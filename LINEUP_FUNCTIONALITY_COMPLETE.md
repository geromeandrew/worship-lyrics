# Complete Lineup Functionality Documentation

## Overview

The lineup functionality allows users to create worship service lineups by selecting songs in order, then generating a single consolidated PowerPoint presentation that merges all the individual song PowerPoint files. The system automatically handles downloading from Google Drive, merging presentations, and uploading the final result back to Google Drive.

## Features

### 🎵 **Lineup Management**
- Create lineups with multiple songs in specific order
- Add/remove songs from lineups
- Reorder songs within lineups
- Set service details (date, type, description)
- Track lineup metadata and status

### 📊 **PowerPoint Generation**
- Merge multiple PowerPoint files into single presentation
- Add title slide with lineup information
- Add song divider slides between each song
- Preserve original slide formatting and content
- Add summary slide at the end
- Generate downloadable PowerPoint files

### ☁️ **Google Drive Integration**
- Automatically create "Lineups" folder in Google Drive
- Upload generated presentations to Google Drive
- Track Google Drive file IDs and names
- Sync lineup metadata with cloud storage

### 🔄 **Smart Processing**
- Handle missing PowerPoint files gracefully
- Skip songs without PowerPoint files
- Comprehensive error handling and logging
- Background processing for large lineups

## API Endpoints

### Lineup CRUD Operations

#### Create Lineup
```http
POST /lineups/
```
**Body:**
```json
{
  "name": "Sunday Morning Service",
  "description": "Regular Sunday worship",
  "service_date": "2024-01-21T10:00:00Z",
  "service_type": "Sunday Service",
  "song_ids": [1, 5, 12, 8]
}
```

**Response:**
```json
{
  "id": 1,
  "name": "Sunday Morning Service",
  "description": "Regular Sunday worship",
  "service_date": "2024-01-21T10:00:00Z",
  "service_type": "Sunday Service",
  "google_drive_file_id": null,
  "google_drive_file_name": null,
  "is_active": true,
  "created_at": "2024-01-21T08:00:00Z",
  "updated_at": null,
  "lineup_songs": [
    {
      "id": 1,
      "lineup_id": 1,
      "song_id": 1,
      "order_index": 1,
      "notes": null,
      "key_override": null,
      "song": {
        "id": 1,
        "title": "Amazing Grace",
        "artist": "John Newton",
        "key": "G",
        "tempo": "Slow",
        "genre": "Hymn",
        "has_powerpoint": true
      }
    }
  ]
}
```

#### List Lineups
```http
GET /lineups/?limit=50&skip=0
```

#### Get Specific Lineup
```http
GET /lineups/{lineup_id}
```

#### Update Lineup
```http
PUT /lineups/{lineup_id}
```
**Body:**
```json
{
  "name": "Updated Lineup Name",
  "description": "Updated description"
}
```

#### Delete Lineup
```http
DELETE /lineups/{lineup_id}
```

### Song Management in Lineups

#### Add Song to Lineup
```http
POST /lineups/{lineup_id}/songs
```
**Body:**
```json
{
  "song_id": 15,
  "order_index": 3,
  "notes": "Play in A instead of G",
  "key_override": "A"
}
```

#### Remove Song from Lineup
```http
DELETE /lineups/{lineup_id}/songs/{lineup_song_id}
```

#### Reorder Songs in Lineup
```http
POST /lineups/{lineup_id}/reorder
```
**Body:**
```json
[1, 3, 2, 4]  // Array of lineup_song_ids in desired order
```

### PowerPoint Generation

#### Generate PowerPoint Presentation
```http
POST /lineups/{lineup_id}/generate-powerpoint?upload_to_drive=true
```

**Response:**
```json
{
  "message": "PowerPoint presentation generated successfully",
  "lineup_id": 1,
  "local_file_path": "/tmp/Sunday_Morning_Service_20240121_100000.pptx",
  "file_size": 2048576,
  "google_drive_file": {
    "id": "1abc123def456...",
    "name": "Sunday_Morning_Service_20240121_100000.pptx",
    "mimeType": "application/vnd.openxmlformats-officedocument.presentationml.presentation"
  },
  "download_url": "/lineups/1/download-powerpoint"
}
```

#### Download PowerPoint Presentation
```http
GET /lineups/{lineup_id}/download-powerpoint
```
**Response:** Binary PowerPoint file download

#### Get PowerPoint Generation Status
```http
GET /lineups/{lineup_id}/powerpoint-status
```

**Response:**
```json
{
  "lineup_id": 1,
  "lineup_name": "Sunday Morning Service",
  "total_songs": 4,
  "songs_with_powerpoint": 3,
  "songs_missing_powerpoint": 1,
  "can_generate": true,
  "google_drive_file_id": "1abc123def456...",
  "google_drive_file_name": "Sunday_Morning_Service_20240121_100000.pptx",
  "has_generated_file": true
}
```

### Utility Endpoints

#### Get Available Songs for Lineups
```http
GET /lineups/songs/available
```

**Response:**
```json
[
  {
    "id": 1,
    "title": "Amazing Grace",
    "artist": "John Newton",
    "key": "G",
    "tempo": "Slow",
    "genre": "Hymn",
    "has_powerpoint": true,
    "google_drive_file_name": "Amazing_Grace.pptx"
  },
  {
    "id": 2,
    "title": "How Great Thou Art",
    "artist": "Carl Boberg",
    "key": "C",
    "tempo": "Medium",
    "genre": "Hymn",
    "has_powerpoint": false,
    "google_drive_file_name": null
  }
]
```

## Database Schema

### Lineups Table
```sql
CREATE TABLE lineups (
    id INTEGER PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    service_date TIMESTAMP,
    service_type VARCHAR(100),
    google_drive_file_id VARCHAR(255),
    google_drive_file_name VARCHAR(255),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP
);
```

### Lineup Songs Table
```sql
CREATE TABLE lineup_songs (
    id INTEGER PRIMARY KEY,
    lineup_id INTEGER REFERENCES lineups(id),
    song_id INTEGER REFERENCES songs(id),
    order_index INTEGER NOT NULL,
    notes TEXT,
    key_override VARCHAR(10),
    UNIQUE(lineup_id, order_index)
);
```

## PowerPoint Merging Process

### 1. **Preparation Phase**
- Validate lineup exists and has songs
- Check which songs have PowerPoint files
- Create temporary working directory

### 2. **Download Phase**
- Download each song's PowerPoint file from Google Drive
- Handle missing files gracefully
- Log download progress and errors

### 3. **Merging Phase**
- Create new presentation with title slide
- For each song in order:
  - Add song divider slide with metadata
  - Copy all slides from song's presentation
  - Preserve formatting and content
- Add summary slide at the end

### 4. **Upload Phase**
- Save merged presentation locally
- Upload to Google Drive "Lineups" folder
- Update lineup record with file metadata
- Clean up temporary files

### 5. **Error Handling**
- Continue processing even if individual songs fail
- Provide detailed error reporting
- Preserve partial results
- Log all operations for debugging

## Slide Structure

### Title Slide
- **Title:** Lineup name
- **Subtitle:** Service date, type, and description

### Song Divider Slides
- **Title:** Song number and title
- **Content:** 
  - Artist information
  - Key (with override if specified)
  - Tempo and genre
  - Special notes for the lineup

### Song Content Slides
- **Original slides** from individual PowerPoint files
- **Preserved formatting** and animations
- **All content** copied exactly as designed

### Summary Slide
- **Title:** "Thank You"
- **Content:**
  - Lineup name
  - Number of songs included
  - Service date
  - Generation timestamp

## Usage Examples

### Creating a Complete Worship Lineup

1. **Create the lineup:**
```bash
curl -X POST "http://localhost:8000/api/lineups/" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Easter Sunday Service",
    "description": "Celebration of resurrection",
    "service_date": "2024-03-31T10:00:00Z",
    "service_type": "Special Service",
    "song_ids": [1, 5, 12, 8, 15]
  }'
```

2. **Check available songs:**
```bash
curl "http://localhost:8000/api/lineups/songs/available"
```

3. **Add additional song:**
```bash
curl -X POST "http://localhost:8000/api/lineups/1/songs" \
  -H "Content-Type: application/json" \
  -d '{
    "song_id": 20,
    "order_index": 6,
    "notes": "Closing song - play softly",
    "key_override": "D"
  }'
```

4. **Reorder songs:**
```bash
curl -X POST "http://localhost:8000/api/lineups/1/reorder" \
  -H "Content-Type: application/json" \
  -d '[1, 3, 2, 4, 5, 6]'
```

5. **Generate PowerPoint:**
```bash
curl -X POST "http://localhost:8000/api/lineups/1/generate-powerpoint?upload_to_drive=true"
```

6. **Download the presentation:**
```bash
curl -O "http://localhost:8000/api/lineups/1/download-powerpoint"
```

## Frontend Integration

### Lineup Creation Page
- **Song Selection:** List all available songs with search/filter
- **Drag & Drop:** Reorder songs visually
- **Song Details:** Show key, tempo, PowerPoint availability
- **Preview:** Show lineup structure before generation

### PowerPoint Generation
- **Status Display:** Show generation progress
- **Error Handling:** Display missing PowerPoint files
- **Download Options:** Direct download or Google Drive link
- **Preview:** Show slide count and file size

## Configuration

### Environment Variables
```env
GOOGLE_DRIVE_CREDENTIALS_FILE=/path/to/service-account.json
GOOGLE_DRIVE_FOLDER_ID=your_main_folder_id
```

### Google Drive Setup
1. The system automatically creates a "Lineups" subfolder
2. Generated presentations are stored with timestamps
3. File naming: `{lineup_name}_{timestamp}.pptx`

## Error Handling

### Common Scenarios
- **Missing PowerPoint files:** Skip songs, continue with others
- **Google Drive errors:** Generate locally, retry upload
- **Large lineups:** Use background processing
- **File corruption:** Detailed error logging and recovery

### Error Response Format
```json
{
  "error": "Failed to generate PowerPoint",
  "details": "Song 'Amazing Grace' PowerPoint file not found",
  "lineup_id": 1,
  "partial_success": true,
  "songs_processed": 3,
  "songs_failed": 1
}
```

## Performance Considerations

### Optimization Strategies
- **Caching:** Store downloaded PowerPoint files temporarily
- **Background Processing:** Handle large lineups asynchronously
- **Batch Operations:** Process multiple songs efficiently
- **File Cleanup:** Automatic cleanup of temporary files

### Scalability
- **Concurrent Processing:** Handle multiple lineup generations
- **Resource Management:** Monitor memory and disk usage
- **API Rate Limits:** Respect Google Drive API quotas
- **Database Optimization:** Efficient queries for large datasets

## Security & Data Protection

### File Security
- **Temporary Files:** Secure cleanup after processing
- **Access Control:** Validate lineup ownership
- **Google Drive:** Service account permissions
- **Data Privacy:** No sensitive content in logs

### Best Practices
- **Input Validation:** Sanitize all user inputs
- **Error Sanitization:** Don't expose internal paths
- **Audit Trail:** Log all lineup operations
- **Backup Strategy:** Google Drive provides redundancy

This comprehensive lineup functionality provides a complete solution for worship service planning and PowerPoint generation, with robust error handling, Google Drive integration, and a user-friendly API.

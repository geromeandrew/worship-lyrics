# Worship Lyrics Management System - Setup Guide

This guide will help you set up and run the complete worship lyrics management application.

## Prerequisites

- **Python 3.8+** (for backend)
- **Node.js 16+** (for frontend)
- **Microsoft PowerPoint** (for high-fidelity PPTX merging on Windows)
- **Google Cloud Console Account** (for Google Drive integration)

## Quick Start

### 1. Backend Setup

1. **Navigate to backend directory:**
   ```bash
   cd backend
   ```

2. **Create and activate virtual environment:**
   ```bash
   python -m venv venv
   venv\Scripts\activate  # Windows
   # source venv/bin/activate  # macOS/Linux
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables:**
   - Copy `.env.example` to `.env`
   - Update the `SECRET_KEY` with a secure random string
   - Configure Google Drive settings (see Google Drive Setup section)

5. **Start the backend server:**
   ```bash
   uvicorn app.main:app --reload
   ```

   The API will be available at `http://localhost:8000`
   API documentation at `http://localhost:8000/docs`

### 2. Frontend Setup

1. **Navigate to frontend directory:**
   ```bash
   cd frontend
   ```

2. **Install dependencies:**
   ```bash
   npm install
   ```

3. **Start the development server:**
   ```bash
   npm run dev
   ```

   The frontend will be available at `http://localhost:3000`

## Google Drive Setup (Required for PowerPoint Features)

### Step 1: Create Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing one
3. Enable the **Google Drive API**:
   - Go to "APIs & Services" > "Library"
   - Search for "Google Drive API"
   - Click "Enable"

### Step 2: Create Service Account

1. Go to "APIs & Services" > "Credentials"
2. Click "Create Credentials" > "Service Account"
3. Fill in service account details:
   - Name: `worship-lyrics-service`
   - Description: `Service account for worship lyrics app`
4. Click "Create and Continue"
5. Skip role assignment (click "Continue")
6. Click "Done"

### Step 3: Generate Service Account Key

1. Click on the created service account
2. Go to "Keys" tab
3. Click "Add Key" > "Create New Key"
4. Select "JSON" format
5. Download the JSON file
6. Save it securely (e.g., `backend/google-credentials.json`)

### Step 4: Create Google Drive Folder

1. Go to [Google Drive](https://drive.google.com)
2. Create a new folder for PowerPoint files (e.g., "Worship Lyrics PPTX")
3. Right-click the folder > "Share"
4. Add the service account email (from the JSON file) with "Editor" permissions
5. Copy the folder ID from the URL (e.g., `https://drive.google.com/drive/folders/FOLDER_ID_HERE`)

### Step 5: Update Backend Configuration

Update `backend/.env`:
```env
GOOGLE_DRIVE_CREDENTIALS_FILE=google-credentials.json
GOOGLE_DRIVE_FOLDER_ID=your_folder_id_here
```

## First Time Usage

### 1. Create Admin User

1. Start both backend and frontend servers
2. Go to `http://localhost:3000/register`
3. Create your first user account
4. This will be your admin account

### 2. Add Your First Song

1. Login to the application
2. Go to "Songs" page
3. Click "Add Song"
4. Fill in song details
5. Upload a PowerPoint file for the song

### 3. Create Your First Lineup

1. Go to "Lineups" page
2. Click "Create Lineup"
3. Add songs to the lineup
4. Export combined PowerPoint presentation

## Features Overview

### Dashboard
- Overview of songs and lineups
- Quick stats and recent items
- Quick action buttons

### Songs Management
- Add, edit, delete songs
- Upload PowerPoint files to Google Drive
- Search and filter songs
- Track song metadata (key, tempo, genre, etc.)

### Lineup Management
- Create service lineups/setlists
- Add/remove songs from lineups
- Reorder songs in lineups
- Export combined PowerPoint presentations

### PowerPoint Integration
- Upload PPTX files to Google Drive
- Automatic merging of multiple presentations
- High-fidelity merging using Microsoft PowerPoint COM (Windows)

## Troubleshooting

### Backend Issues

**"Module not found" errors:**
```bash
# Make sure virtual environment is activated
venv\Scripts\activate
pip install -r requirements.txt
```

**Database errors:**
```bash
# Delete the database file and restart
rm worship_lyrics.db
uvicorn app.main:app --reload
```

**Google Drive API errors:**
- Verify service account JSON file path
- Check folder ID is correct
- Ensure service account has access to the folder

### Frontend Issues

**"Cannot resolve module" errors:**
```bash
# Clear node modules and reinstall
rm -rf node_modules package-lock.json
npm install
```

**API connection errors:**
- Ensure backend is running on port 8000
- Check CORS settings in backend `.env`

### PowerPoint Merging Issues

**COM automation errors (Windows):**
- Ensure Microsoft PowerPoint is installed
- Run as administrator if needed
- Check that `pywin32` is installed: `pip install pywin32`

**File access errors:**
- Verify Google Drive credentials
- Check internet connection
- Ensure files exist in Google Drive

## Production Deployment

### Backend Deployment

1. **Update environment variables:**
   ```env
   SECRET_KEY=your-production-secret-key-very-long-and-random
   DATABASE_URL=postgresql://user:pass@host:port/dbname  # For PostgreSQL
   ALLOWED_ORIGINS=["https://yourdomain.com"]
   ```

2. **Use production WSGI server:**
   ```bash
   pip install gunicorn
   gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker
   ```

### Frontend Deployment

1. **Build for production:**
   ```bash
   npm run build
   ```

2. **Serve static files:**
   - Use nginx, Apache, or any static file server
   - Point to the `dist` directory

### Database Migration

For production, consider using PostgreSQL:

1. **Install PostgreSQL adapter:**
   ```bash
   pip install psycopg2-binary
   ```

2. **Update DATABASE_URL in .env**

3. **Use Alembic for migrations:**
   ```bash
   pip install alembic
   alembic init alembic
   # Configure alembic.ini and create migrations
   ```

## Security Considerations

1. **Change default secret key** in production
2. **Use HTTPS** for production deployment
3. **Secure Google Drive credentials** - never commit to version control
4. **Regular backups** of database and Google Drive folder
5. **User access control** - implement proper authentication

## Support

For issues and questions:
1. Check the troubleshooting section above
2. Review API documentation at `http://localhost:8000/docs`
3. Check application logs for error details

## License

MIT License - see LICENSE file for details.

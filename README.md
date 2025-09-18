# Worship Lyrics Management System

A comprehensive worship lyrics management application built with FastAPI (backend) and React (frontend) that allows churches to manage song libraries, create service lineups, and combine PowerPoint presentations from Google Drive.

## Features

- 📚 **Song Library Management**: Add, edit, delete, and organize worship songs
- 📋 **Lineup Creation**: Create service lineups with multiple songs
- 📊 **Dashboard**: Overview of songs, recent lineups, and quick actions
- 🔍 **Search & Filter**: Find songs by title, artist, key, or tags
- 📁 **Google Drive Integration**: Store and manage PowerPoint files
- 📄 **PowerPoint Merging**: Combine multiple song presentations into one
- 🎨 **Modern UI**: Beautiful, responsive design with Tailwind CSS
- 🔐 **Authentication**: Secure user management

## Tech Stack

### Backend
- FastAPI (Python web framework)
- SQLAlchemy (ORM)
- SQLite (Database)
- Google Drive API
- python-pptx (PowerPoint manipulation)
- Pydantic (Data validation)

### Frontend
- React 18
- TypeScript
- Tailwind CSS
- React Router
- Axios (HTTP client)
- React Query (State management)

## Project Structure

```
worship-lyrics/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── api/
│   │   ├── core/
│   │   └── services/
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── services/
│   │   ├── types/
│   │   └── utils/
│   ├── package.json
│   └── tailwind.config.js
└── README.md
```

## Setup Instructions

### Backend Setup

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```

2. Create a virtual environment:
   ```bash
   python -m venv venv
   venv\Scripts\activate  # Windows
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Set up environment variables:
   ```bash
   copy .env.example .env
   # Edit .env with your Google Drive API credentials
   ```

5. Run the development server:
   ```bash
   uvicorn app.main:app --reload
   ```

### Frontend Setup

1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Start the development server:
   ```bash
   npm start
   ```

## API Documentation

Once the backend is running, visit `http://localhost:8000/docs` for interactive API documentation.

## Google Drive Setup

1. Go to the [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Enable the Google Drive API
4. Create credentials (Service Account)
5. Download the JSON key file
6. Add the service account email to your Google Drive folder with edit permissions

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

MIT License

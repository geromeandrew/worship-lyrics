from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .core.config import settings
from .core.database import Base, engine
from .api import auth as auth_router
from .api import songs as songs_router
from .api import lineups as lineups_router
from .api import export as export_router

# Create DB tables (simple approach without Alembic for initial setup)
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Worship Lyrics API", version="0.1.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(auth_router.router, prefix="/api")
app.include_router(songs_router.router, prefix="/api")
app.include_router(lineups_router.router, prefix="/api")
app.include_router(export_router.router, prefix="/api")


@app.get("/api/health")
def health_check():
    return {"status": "ok"}

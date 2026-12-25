from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.database import Base, engine
from app.models import (  # noqa: F401
    Citation,
    Document,
    DocumentChunk,
    Question,
    Subject,
    User,
)
from app.routers.auth import router as auth_router
from app.routers.dashboard import router as dashboard_router
from app.routers.documents import router as documents_router
from app.routers.me import router as me_router
from app.routers.questions import router as questions_router
from app.routers.subjects import router as subjects_router

# Initialize database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Prepzyra API",
    description="Backend API for Prepzyra",
    version="1.0.0",
)

# Frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://jubilant-disco-77rr5v4wp54cwwj4-5173.app.github.dev",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API routes
app.include_router(auth_router)
app.include_router(me_router)
app.include_router(subjects_router)
app.include_router(documents_router)
app.include_router(questions_router)
app.include_router(dashboard_router)


@app.get("/")
def home():
    return {
        "message": "Welcome to Prepzyra API",
        "status": "running",
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
    }

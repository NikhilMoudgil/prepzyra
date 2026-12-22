
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.database import Base, engine
from app.models.user import User
from app.routers.auth import router as auth_router

# Initialize database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Prepzyra API",
    description="Backend API for Prepzyra",
    version="1.0.0"
)

# Frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://jubilant-disco-77rr5v4wp54cwwj4-5173.app.github.dev",
        "http://localhost:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

# Register authentication routes
app.include_router(auth_router)


@app.get("/")
def home():
    return {
        "message": "Welcome to Prepzyra API",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }

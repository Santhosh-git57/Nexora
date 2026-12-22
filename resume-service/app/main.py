
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes.resume import router as resume_router

from app.services.candidate_index import (
    initialize_database,
    index_existing_resumes,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_database()

    storage_dir = (
        Path(__file__).resolve().parents[1]
        / "storage"
        / "resumes"
    )

    indexed_count = index_existing_resumes(storage_dir)

    print(
        f"Candidate index initialized. "
        f"New resumes indexed: {indexed_count}"
    )

    yield


app = FastAPI(
    title="NEXORA Resume Service",
    description="AI-powered Resume Processing and Candidate Sourcing",
    version="1.0.0",
    lifespan=lifespan,
)


# Allow our React frontend to communicate with FastAPI.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(
    resume_router,
    prefix="/api/v1/resumes",
    tags=["Resume Management"],
)


@app.get("/")
def home():
    return {
        "message": "Welcome to NEXORA Resume Service",
        "status": "running",
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "resume-service",
    }

# app/main.py

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.routes import router

# Database
from db.database import engine
from db.models import Base


# ✅ CREATE DATABASE TABLES BEFORE APP STARTS
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Indian Personalized Diet Recommendation System",
    description="ML-based diet recommendation using Indian food data",
    version="1.0"
)

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={"detail": exc.errors(), "body": exc.body},
    )


# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Root route (IMPORTANT)
@app.get("/")
def root():
    return {
        "message": "Indian Personalized Diet Recommendation System API is running",
        "docs": "http://127.0.0.1:8001/docs"
    }

# Include API routes
app.include_router(router)

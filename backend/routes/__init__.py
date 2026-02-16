# backend/routes/__init__.py

from fastapi import APIRouter
from .generate_app import router as generate_app

# Create a global router for the backend API
api_router = APIRouter()

# Register all subrouters
api_router.include_router(generate_app, tags=["App Generation"])

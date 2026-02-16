#backend/main.py

# FastAPI entrypoint
"""
main.py — FastAPI entry point for AI App Builder backend
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from dotenv import load_dotenv
import os
import uvicorn
import traceback
# Import API routes
from backend.routes import api_router

# Load environment variables from .env
load_dotenv()

# Create FastAPI app
app = FastAPI(
    title="AI App Builder",
    description=(
        "An AI-powered system that generates full-stack apps from natural language descriptions. "
        "It uses multiple agents (planner, requirements, research, codegen, packager) coordinated by an orchestrator."
    ),
    version="1.0.0"
)

# Configure CORS
origins = [
    "http://localhost:3000",  # React/Vue frontend (if used)
    "http://127.0.0.1:3000",
    "*",                      # For development only — restrict in production
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include all API routers (from routes/__init__.py)
app.include_router(api_router, prefix="/api")

# Root route
@app.get("/", tags=["Root"])
async def root():
    """
    Basic health-check endpoint.
    """
    return {"message": "🚀 AI App Builder backend is running!"}

# Global exception handler (optional)
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    print("\n--- BACKEND ERROR TRACEBACK ---")
    traceback.print_exc()
    print("--- END TRACEBACK ---\n")

    return JSONResponse(
        status_code=500,
        content={
            "status": "error",
            "detail": str(exc),
        },
    )

# Run server
if __name__ == "__main__":
    port = int(os.getenv("PORT", 8000))
    uvicorn.run("backend.main:app", host="0.0.0.0", port=port, reload=True)

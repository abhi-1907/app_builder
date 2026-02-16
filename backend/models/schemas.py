# Pydantic schemas for input/output
# backend/models/schemas.py

from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional


# 1️⃣ ---------- User Input Schema ----------
class AppRequest(BaseModel):
    """Schema for incoming user request to generate an app."""
    idea: str = Field(..., description="User's app idea or description.")
    features: Optional[List[str]] = Field(None, description="List of specific features requested by user.")
    platform: Optional[str] = Field(default="web", description="Type of app to generate (web, mobile, desktop).")
    complexity: Optional[str] = Field(default="medium", description="App complexity: low, medium, or high.")


# 2️⃣ ---------- Common Agent Output ----------
class AgentOutput(BaseModel):
    """Generic response from any agent."""
    success: bool = True
    message: Optional[str] = None
    data: Optional[Dict[str, Any]] = None


# 3️⃣ ---------- Planner Agent Output ----------
class PlannerOutput(BaseModel):
    """High-level plan for app structure."""
    app_name: str
    description: str
    modules: List[Dict[str, Any]]  # Example: [{"name": "Auth", "features": ["Login", "Signup"]}]
    frontend_framework: str
    backend_framework: str
    database: Optional[str] = None


# 4️⃣ ---------- Requirements Agent Output ----------
class RequirementsOutput(BaseModel):
    """Identified library and dependency requirements."""
    libraries: List[str]
    system_packages: Optional[List[str]] = None
    notes: Optional[str] = None


# 5️⃣ ---------- Research Agent Output ----------
class ResearchOutput(BaseModel):
    """Research results (best practices, API usage, tools, etc.)"""
    summaries: Dict[str, str]  # key = topic, value = short researched info
    references: Optional[List[str]] = None  # URLs, docs, etc.


# 6️⃣ ---------- Code Generation Agent Output ----------
class CodegenOutput(BaseModel):
    """Generated code artifacts."""
    files: Dict[str, str]  # key = filepath, value = code
    notes: Optional[str] = None


# 7️⃣ ---------- Packager Agent Output ----------
class PackagerOutput(BaseModel):
    """Final packaged app details."""
    archive_path: str
    size_kb: float
    included_files: List[str]

#backend/routes/generate_app.py


from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from backend.core.orchestrator import OrchestratorAgent
import base64
import os
import traceback
router = APIRouter()


# ==========================
# 📦 Request / Response Models
# ==========================
class AppRequest(BaseModel):
    idea: str
    features: list[str]
    platform: str
    complexity: str


class AppResponse(BaseModel):
    summary: dict
    zip_data: str  # base64 or hex encoded


# ==========================
# 🚀 Main Route
# ==========================
@router.post("/generate_app", response_model=AppResponse)
async def generate_app(request: AppRequest):
    print("✅ Route hit: /api/generate_app")
    print(f"Request received: {request}")

    try:
        print("⚙️ Initializing OrchestratorAgent...")
        orchestrator = OrchestratorAgent()
        print("✅ Orchestrator initialized")

        print("🚀 Running pipeline...")
        user_prompt = (
        f"App idea: {request.idea}\n"
        f"Features: {', '.join(request.features)}\n"
        f"Platform: {request.platform}\n"
        f"Complexity: {request.complexity}"
    )
        print("User prompt:", user_prompt)
        result = orchestrator.run(user_prompt)
        print("✅ Pipeline finished")
        print("Result:", result)

        # Extract package path safely
        zip_path = None
        if result:
            zip_path = (
                result.get("final_output", {}).get("package_path")
                or result.get("package_path")
                or result.get("steps", {}).get("package_path")
            )

        # Build a simple summary for frontend
        summary = {
            "status": result.get("status"),
            "app_name": result.get("final_output", {}).get("app_name"),
            "timestamp": result.get("timestamp"),
            "steps": result.get("steps", {})
        } if result else {}

        print("🗂 Checking zip path:", zip_path)
        

        if not zip_path or not os.path.exists(zip_path):
            raise HTTPException(status_code=500, detail=f"ZIP file not found: {zip_path}")

        with open(zip_path, "rb") as f:
            zip_bytes = f.read()

        zip_hex = zip_bytes.hex()
        print("✅ ZIP encoded, returning response")

        return AppResponse(summary=summary, zip_data=zip_hex)

    except Exception as e:
        print("❌ ERROR OCCURRED:")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Error during generation: {e}")
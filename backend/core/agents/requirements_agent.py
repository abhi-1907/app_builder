# backend/core/agents/requirements_agent.py

import json
from typing import Dict, Any
from backend.core.base_agent import BaseAgent
from backend.utils.ollama_client import call_ollama
from backend.utils.web_search import search_web


class RequirementsAgent(BaseAgent):
    """
    The RequirementsAgent analyzes the user's natural language input and converts it into
    a structured set of requirements (JSON format).
    
    Example input:
        "I want an expense tracker where users can log daily expenses, 
         view charts, and export reports to PDF."

    Example output:
        {
            "app_name": "Expense Tracker",
            "app_type": "Web Application",
            "purpose": "Track and visualize expenses",
            "frontend_features": ["User Dashboard", "Add Expense Form", "Charts"],
            "backend_features": ["Expense API", "User Auth", "PDF Export"],
            "database_required": true,
            "authentication_required": true,
            "suggested_stack": {
                "frontend": ["HTML","CSS","Javascript"],
                "backend": ["FastAPI","Python"],
                "database": "SQLite"
            }
        }
    """

    def __init__(self):
        super().__init__("RequirementsAgent")
        

    def run(self, user_input: str) -> Dict[str, Any]:
        print(f"[{self.name}] Extracting structured requirements...")


        # Step 2: Build system prompt for Llama
        system_prompt = f"""
        You are an expert software architect and project planner.
        Your job is to convert user requirements into a clear, structured JSON
        describing what kind of app needs to be built.
        
        Return only JSON, no explanation.
        """

        # Step 3: Construct prompt
        prompt = f"""
        USER REQUIREMENT:
        {user_input}


        Generate a JSON specification describing:
        - app_name
        - app_type (e.g., web, mobile, desktop)
        - purpose
        - frontend_features
        - backend_features
        - authentication_required (true/false)
        - database_required (true/false)
        - database_entities (if any)
        - suggested_stack (frontend, backend, db)
        - special_requirements (file upload, AI, charts, pdf, etc.)
        """

        # Step 4: Call local Llama 3 via Ollama
        raw_output = call_ollama(model="llama3", prompt=system_prompt + "\n" + prompt)

        # Step 5: Extract valid JSON
        structured_output = self._parse_json_output(raw_output)

        print(f"[{self.name}] Extracted successfully.")
        return structured_output

    def _parse_json_output(self, text: str) -> Dict[str, Any]:
        """Try to safely extract JSON block from model output."""
        try:
            json_start = text.find("{")
            json_end = text.rfind("}") + 1
            json_str = text[json_start:json_end]
            return json.loads(json_str)
        except Exception as e:
            print(f"[{self.name}] Failed to parse JSON: {e}")
            return {"error": "Invalid JSON from model", "raw_output": text}

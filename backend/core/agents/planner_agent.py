# backend/core/agents/planner_agent.py

import json
from typing import Dict, Any
from backend.core.base_agent import BaseAgent
from backend.utils.ollama_client import call_ollama


class PlannerAgent(BaseAgent):
    """
    The PlannerAgent takes the analyzed app requirements and researched
    technologies to generate a full technical plan of the app.

    It defines:
    - Project architecture
    - Frontend and backend file structure
    - API endpoints
    - Database schema
    - Data flow and module relationships

    This version is simplified for:
    - Frontend: HTML, CSS, JavaScript (no frameworks)
    - Backend: Python (FastAPI)
    """

    def __init__(self):
        super().__init__("PlannerAgent")

    def run(self, requirements: Dict[str, Any], research: Dict[str, Any]) -> Dict[str, Any]:
        print(f"[{self.name}] Creating app architecture plan...")

        # Step 1: Combine requirements and research
        merged_context = {
            "user_requirements": requirements,
            "web_research_requirements": research
        }

        # Step 2: Define system-level role
        system_prompt = f"""
        You are a meticulous full-stack architect.
        Generate a complete, production-ready **app plan** as valid JSON ONLY.
        Do NOT include explanations, introductions,extra texts or markdown formatting.
        If the plan is long, continue until the JSON is complete.


        All output must be a single JSON object with **no extra text before or after**.
        Validate JSON before returning.
        """


        # Step 3: Define expected JSON structure
        user_prompt = f"""
APP CONTEXT:
{json.dumps(merged_context, indent=2)}

Generate a JSON object with EXACTLY the following schema.
Do NOT add extra keys.
Do NOT change data types.

SCHEMA (STRICT):

{{
  "app_name": "string",
  "architecture_overview": "string",

  "frontend": {{
    "language": ["string"],
    "framework": "string",
    "pages": [
      {{
        "name": "string",
        "description": "string"
      }}
    ],
    "file_structure": [
      {{
        "path": "string"
      }}
    ]
  }},

  "backend": {{
    "language": ["string"],
    "framework": "string",
    "endpoints": [
      {{
        "method": "GET|POST|PUT|DELETE",
        "path": "string",
        "description": "string"
      }}
    ],
    "models": [
      {{
        "name": "string",
        "fields": {{
          "field_name": "type"
        }}
      }}
    ],
    "file_structure": [
      {{
        "path": "string"
      }}
    ]
  }},

  "database": {{
    "type": "string|null",
    "tables": [
      {{
        "name": "string",
        "fields": {{
          "field_name": "type"
        }}
      }}
    ]
  }},

  "integration_points": ["string"],
  "dev_instructions": ["string"]
}}

RULES:
- file_structure MUST be a list of objects with ONLY a "path" key.
- "path" must be a relative file path (e.g., "routes/tasks.js").
- Do NOT return strings directly inside file_structure.
- Do NOT invent additional schema fields.
"""


        # Step 4: Query LLaMA3 via Ollama
        ai_output = call_ollama("llama3", system_prompt + "\n" + user_prompt)

        # Step 5: Parse JSON safely
        plan = self._parse_json_output(ai_output)

        print(f"[{self.name}] Planning complete.")
        return plan

    def _parse_json_output(self, text: str) -> Dict[str, Any]:
        """Extract and validate JSON from AI response."""
        try:
            json_start = text.find("{")
            json_end = text.rfind("}") + 1
            json_str = text[json_start:json_end]
            return json.loads(json_str)
        except Exception as e:
            print(f"[{self.name}] Failed to parse JSON: {e}")
            return {"error": "Invalid JSON from AI", "raw_output": text}

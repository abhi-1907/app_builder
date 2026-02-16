# backend/core/agents/research_agent.py

import json
from typing import Dict, Any, List
from backend.core.base_agent import BaseAgent
from backend.utils.ollama_client import call_ollama
from backend.utils.web_search import search_web


class ResearchAgent(BaseAgent):
    """
    The ResearchAgent analyzes the structured requirements and finds suitable
    frameworks, libraries, and APIs that can implement those features efficiently.
    
    It searches online, gathers candidate tools, and uses LLaMA3 to select
    the best ones with justifications.
    """

    def __init__(self, enable_web_context: bool = True):
        super().__init__("ResearchAgent")
        self.enable_web_context = enable_web_context

    def run(self, requirements: Dict[str, Any]) -> Dict[str, Any]:
        print(f"[{self.name}] Researching libraries and frameworks...")

        app_name = requirements.get("app_name", "Unknown App")
        backend_features = requirements.get("backend_features", [])
        frontend_features = requirements.get("frontend_features", [])
        special_reqs = requirements.get("special_requirements", [])

        query_topics = backend_features + frontend_features + special_reqs

        # Step 1: Web search (if enabled)
        search_snippets: List[str] = []
        if self.enable_web_context:
            print(f"[{self.name}] Searching online for libraries...")
            for topic in query_topics:
                results = search_web(f"best libraries for {topic}")
                search_snippets.extend(results[:3])

        web_context = "\n".join(search_snippets[:10])

        # Step 2: Build AI prompt
        system_prompt = f"""
        You are a senior AI software engineer and researcher.
        Given the app requirements and online data, select the most suitable frameworks
        and libraries for the app.

        Respond ONLY in JSON.
        """

        user_prompt = f"""
        APP REQUIREMENTS:
        {json.dumps(requirements, indent=2)}

        ONLINE INFORMATION:
        {web_context}

        Generate JSON with the following format:
        {{
            "frontend_stack": {{
                "framework": "HTML, javascript, css etc.",
                "libraries": [
                    {{"name": "library_name", "purpose": "why needed", "install": "npm install library_name"}}
                ]
            }},
            "backend_stack": {{
                "framework": "FastAPI or Python etc.",
                "libraries": [
                    {{"name": "library_name", "purpose": "why needed", "install": "pip install library_name"}}
                ]
            }},
            "ai_tools": [
                {{"name": "OpenAI API or Ollama", "purpose": "AI processing"}}
            ],
            "other_tools": [
                {{"name": "python-pptx", "purpose": "PPTX export"}}
            ]
        }}
        """

        # Step 3: Query local LLaMA3 via Ollama
        ai_output = call_ollama("llama3", system_prompt + "\n" + user_prompt)

        # Step 4: Parse JSON
        result = self._parse_json_output(ai_output)

        print(f"[{self.name}] Research completed successfully.")
        return result

    def _parse_json_output(self, text: str) -> Dict[str, Any]:
        """Extract valid JSON from LLaMA3 response."""
        try:
            json_start = text.find("{")
            json_end = text.rfind("}") + 1
            json_str = text[json_start:json_end]
            return json.loads(json_str)
        except Exception as e:
            print(f"[{self.name}] Failed to parse JSON: {e}")
            return {"error": "Invalid JSON from AI", "raw_output": text}

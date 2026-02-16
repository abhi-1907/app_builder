# Base class for all agents
# backend/agents/base_agent.py

import requests
import json
import os
from typing import Any, Dict, Optional


class BaseAgent:
    """
    Base class for all AI agents in the App Builder system.
    Handles:
      - Communication with Ollama (local model)
      - Standardized response formatting
      - Error handling and logging
    """

    def __init__(self, model_name: str = "llama3:8b", base_url: str = "http://localhost:11434/api/generate"):
        self.name = model_name
        self.base_url = base_url

    def _query_ollama(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """
        Sends a prompt to the Ollama API and returns the generated text response.
        """

        if not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        payload = {
            "model": self.model_name,
            "prompt": prompt,
            "stream": False
        }

        # Optional system-level context (helps set role/persona)
        if system_prompt:
            payload["system"] = system_prompt

        try:
            response = requests.post(self.base_url, json=payload)
            response.raise_for_status()
            data = response.json()
            return data.get("response", "").strip()
        except Exception as e:
            print(f"[BaseAgent Error] Ollama query failed: {e}")
            return ""

    def _parse_json_response(self, text: str) -> Dict[str, Any]:
        """
        Attempts to parse text response as JSON. 
        If parsing fails, returns {'raw_text': text}.
        """
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            # Fallback if Ollama returns plain text instead of JSON
            return {"raw_text": text}

    def generate(self, prompt: str, system_prompt: Optional[str] = None, expect_json: bool = False) -> Any:
        """
        General-purpose generation function.
        If expect_json=True, it tries to parse and return structured data.
        """
        print(f"\n🧠 [BaseAgent] Sending prompt to {self.model_name}...\n")
        response = self._query_ollama(prompt, system_prompt)

        if expect_json:
            return self._parse_json_response(response)
        return response

    def save_json(self, data: Dict[str, Any], filepath: str):
        """
        Utility method to save JSON data to a file.
        """
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)
        print(f"✅ JSON saved to {filepath}")

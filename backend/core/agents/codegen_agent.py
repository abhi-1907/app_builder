import os
import json
import shutil
import re
from typing import Dict, Any

from backend.core.base_agent import BaseAgent
from backend.utils.file_utils import ensure_dir, write_file
from backend.utils.lmstudio_client import call_lmstudio


class CodeGenAgent(BaseAgent):
    """
    Generates full application code using DeepSeek-Coder
    and maintains a persistent semantic code memory.
    """

    CODE_MODEL = "deepseek-coder-6.7b-instruct"
    CONTEXT_FILENAME = ".code_context.json"

    def __init__(self):
        super().__init__("CodeGenAgent")

    # =====================================================
    # MAIN ENTRY
    # =====================================================

    def run(self, plan: Dict[str, Any], output_dir="generated_apps") -> str:
        app_name = plan.get("app_name", "UntitledApp").replace(" ", "_")
        app_dir = os.path.join(output_dir, app_name)

        if os.path.exists(app_dir):
            shutil.rmtree(app_dir)

        ensure_dir(app_dir)

        self._init_code_context(app_dir)

        backend_dir = os.path.join(app_dir, "backend")
        frontend_dir = os.path.join(app_dir, "frontend")

        ensure_dir(backend_dir)
        ensure_dir(frontend_dir)

        self._generate_backend_code(plan.get("backend", {}), backend_dir, app_dir)
        self._generate_frontend_code(plan.get("frontend", {}), frontend_dir, app_dir)

        print(f"[{self.name}] ✅ App generated at {app_dir}")
        return app_dir

    # =====================================================
    # BACKEND GENERATION
    # =====================================================

    def _generate_backend_code(self, backend_plan, backend_dir, app_dir):
        if not backend_plan:
            return

        for item in backend_plan.get("file_structure", []):
            filepath = item["path"] if isinstance(item, dict) else item
            full_path = os.path.join(backend_dir, filepath)

            if filepath.endswith("/") or not os.path.splitext(filepath)[1]:
                os.makedirs(full_path, exist_ok=True)
                continue

            ensure_dir(os.path.dirname(full_path))

            context = self._load_code_context(app_dir)

            prompt = f"""
Generate production-ready backend code.

FILE:
{filepath}

ARCHITECTURE:
{json.dumps(backend_plan, indent=2)}

EXISTING CODE CONTEXT:
{json.dumps(context, indent=2)}

RULES:
- Follow architecture strictly
- Output ONLY code
- Wrap with <BEGIN_CODE> and <END_CODE>
"""

            raw = call_lmstudio(
                model=self.CODE_MODEL,
                system_prompt="You are a senior backend engineer.",
                prompt=prompt
            )

            code = self._clean_code(raw)
            write_file(full_path, code)

            meta = self._extract_metadata(filepath, code)
            self._update_code_context(app_dir, meta)

            print(f"[Backend] {filepath}")

    # =====================================================
    # FRONTEND GENERATION
    # =====================================================

    def _generate_frontend_code(self, frontend_plan, frontend_dir, app_dir):
        if not frontend_plan:
            return

        for item in frontend_plan.get("file_structure", []):
            filepath = item["path"] if isinstance(item, dict) else item
            full_path = os.path.join(frontend_dir, filepath)

            if filepath.endswith("/") or not os.path.splitext(filepath)[1]:
                os.makedirs(full_path, exist_ok=True)
                continue

            ensure_dir(os.path.dirname(full_path))

            context = self._load_code_context(app_dir)

            prompt = f"""
Generate production-ready frontend code.

FILE:
{filepath}

ARCHITECTURE:
{json.dumps(frontend_plan, indent=2)}

EXISTING CODE CONTEXT:
{json.dumps(context, indent=2)}

RULES:
- Follow architecture strictly
- Output ONLY code
- Wrap with <BEGIN_CODE> and <END_CODE>
"""

            raw = call_lmstudio(
                model=self.CODE_MODEL,
                system_prompt="You are a senior frontend engineer.",
                prompt=prompt
            )

            code = self._clean_code(raw)
            write_file(full_path, code)

            meta = self._extract_metadata(filepath, code)
            self._update_code_context(app_dir, meta)

            print(f"[Frontend] {filepath}")

    # =====================================================
    # CODE CLEANING
    # =====================================================

    def _clean_code(self, text: str) -> str:
        if not text:
            return ""

        match = re.search(r"<BEGIN_CODE>(.*?)<END_CODE>", text, re.S)
        if match:
            text = match.group(1)

        text = re.sub(r"```[\s\S]*?```", lambda m: m.group(0)[3:-3], text)
        text = re.sub(r"```[\w\s]*", "", text)
        text = re.sub(r"```", "", text)

        return text.strip()

    # =====================================================
    # METADATA EXTRACTION
    # =====================================================

    def _extract_metadata(self, filepath: str, code: str) -> dict:
        prompt = f"""
Analyze the following file and extract metadata.

FILE:
{filepath}

CODE:
{code}

Return JSON ONLY:
{{
  "file": "{filepath}",
  "functions": [],
  "classes": [],
  "variables": [],
  "routes": [],
  "exports": []
}}
"""

        raw = call_lmstudio(
            model=self.CODE_MODEL,
            system_prompt="You analyze code.",
            prompt=prompt
        )

        try:
            return json.loads(raw)
        except:
            return {"file": filepath}

    # =====================================================
    # CODE CONTEXT MEMORY
    # =====================================================

    def _init_code_context(self, app_dir):
        path = os.path.join(app_dir, self.CONTEXT_FILENAME)
        with open(path, "w") as f:
            json.dump({"files": {}}, f, indent=2)

    def _load_code_context(self, app_dir):
        path = os.path.join(app_dir, self.CONTEXT_FILENAME)
        if not os.path.exists(path):
            return {"files": {}}
        with open(path) as f:
            return json.load(f)

    def _update_code_context(self, app_dir, meta: dict):
        path = os.path.join(app_dir, self.CONTEXT_FILENAME)

        with open(path) as f:
            context = json.load(f)

        context["files"][meta.get("file")] = meta

        with open(path, "w") as f:
            json.dump(context, f, indent=2)

# backend/core/agents/orchestrator_agent.py

import json
import traceback
from datetime import datetime
from backend.core.base_agent import BaseAgent
from backend.core.agents.requirements_agent import RequirementsAgent
from backend.core.agents.research_agent import ResearchAgent
from backend.core.agents.planner_agent import PlannerAgent
from backend.core.agents.codegen_agent import CodeGenAgent
from backend.core.agents.packager_agent import PackagerAgent


class OrchestratorAgent(BaseAgent):
    """
    The OrchestratorAgent manages the full workflow of the AI App Builder:
    1. Analyze user idea
    2. Research tools/libraries
    3. Plan architecture
    4. Generate full code
    5. Package into a zip
    """

    def __init__(self):
        super().__init__("OrchestratorAgent")

        # Initialize all sub-agents
        self.requirements_agent = RequirementsAgent()
        self.research_agent = ResearchAgent()
        self.planner_agent = PlannerAgent()
        self.codegen_agent = CodeGenAgent()
        self.packager_agent = PackagerAgent()

    def run(self, user_prompt: str) -> dict:
        """
        Execute the full workflow.
        :param user_prompt: Description of what kind of app the user wants
        :return: Dictionary with results and final package path
        """
        print(f"\n=== 🚀 {self.name} started workflow ===")
        workflow_result = {
            "user_prompt": user_prompt,
            "timestamp": datetime.now().isoformat(),
            "status": "started",
            "steps": {}
        }

        try:
            # Step 1: Analyze user requirements
            print(f"\n[{self.name}] Step 1: Analyzing requirements...")
            requirements = self.requirements_agent.run(user_prompt)
            workflow_result["steps"]["requirements"] = requirements

            # Step 2: Research appropriate tools, frameworks, APIs
            print(f"\n[{self.name}] Step 2: Researching technologies...")
            research = self.research_agent.run(requirements)
            workflow_result["steps"]["research"] = research

            # Step 3: Create app architecture and plan
            print(f"\n[{self.name}] Step 3: Planning architecture...")
            plan = self.planner_agent.run(requirements, research)
            workflow_result["steps"]["plan"] = plan

            # Step 4: Generate frontend and backend code
            print(f"\n[{self.name}] Step 4: Generating code...")
            app_dir = self.codegen_agent.run(plan)
            workflow_result["steps"]["app_dir"] = app_dir

            # Step 5: Package everything into a distributable ZIP
            print(f"\n[{self.name}] Step 5: Packaging app...")
            package_path = self.packager_agent.run(
                app_dir=app_dir,
                metadata={
                    "user_prompt": user_prompt,
                    "requirements": requirements,
                    "research": research,
                    "plan": plan
                }
            )
            workflow_result["steps"]["package_path"] = package_path

            workflow_result["status"] = "success"
            workflow_result["final_output"] = {
                "app_name": plan.get("app_name", "UnnamedApp"),
                "package_path": package_path
            }

            print(f"\n✅ [{self.name}] Workflow complete! Final package: {package_path}")
            return workflow_result

        except Exception as e:
            error_trace = traceback.format_exc()
            print(f"\n❌ [{self.name}] ERROR: {e}\n{error_trace}")
            workflow_result["status"] = "failed"
            workflow_result["error"] = str(e)
            workflow_result["traceback"] = error_trace
            return workflow_result

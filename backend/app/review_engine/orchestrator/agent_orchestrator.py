import asyncio
from typing import Dict, Any, List
from backend.app.ai_agents.architect.architect_agent import ArchitectAgent
from backend.app.ai_agents.coordinator.coordinator_agent import CoordinatorAgent
from backend.app.ai_agents.documentation.doc_agent import DocumentationAgent
from backend.app.ai_agents.planner.planner_agent import PlannerAgent
from backend.app.ai_agents.reviewer.reviewer_agent import ReviewerAgent
from backend.app.ai_agents.security.security_agent import SecurityAgent
from backend.app.infrastructure.llm.client import LLMClient


class AgentReviewOrchestrator:

    def __init__(self, llm_provider=None):
        self.llm = llm_provider or LLMClient()
        self.planner = PlannerAgent(self.llm)
        self.architect = ArchitectAgent(self.llm)
        self.security = SecurityAgent(self.llm)
        self.reviewer = ReviewerAgent(self.llm)
        self.doc_agent = DocumentationAgent(self.llm)
        self.coordinator = CoordinatorAgent(self.llm)

    async def execute_multi_agent_review(self, code_content: str) -> Dict[str, Any]:
        # 1. Run Planner
        plan_report = await self.planner.analyze(code_content)

        # 2. Run Parallel Domain Specialists
        reports = await asyncio.gather(
            self.architect.analyze(code_content),
            self.security.analyze(code_content),
            self.reviewer.analyze(code_content),
            self.doc_agent.analyze(code_content)
        )

        all_reports: List[Dict[str, Any]] = [plan_report] + list(reports)

        # 3. Coordinator synthesizes final evaluation
        final_summary = await self.coordinator.analyze(
            code_content,
            context={"agent_reports": all_reports}
        )

        return {
            "summary": final_summary.get("final_synthesis"),
            "agent_reports": all_reports
        }

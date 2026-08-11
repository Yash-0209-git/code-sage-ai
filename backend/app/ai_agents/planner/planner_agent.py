from typing import Dict, Any
from backend.app.ai_agents.base_agent import BaseAIAgent


class PlannerAgent(BaseAIAgent):

    def __init__(self, llm_provider):
        super().__init__(
            agent_name="Review Planner",
            role_description="Analyzes project structure and designs an optimal review strategy.",
            llm_provider=llm_provider
        )

    async def analyze(self, code_content: str, context: Dict[str, Any] | None = None) -> Dict[str, Any]:
        prompt = f"Planner: Create a review plan for the following code:\n\n{code_content[:1500]}"
        response = await self.llm.generate_completion(prompt, system_instruction=self.role_description)
        return {
            "agent_name": self.agent_name,
            "analysis": response,
            "status": "completed"
        }

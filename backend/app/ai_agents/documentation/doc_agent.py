from typing import Dict, Any
from backend.app.ai_agents.base_agent import BaseAIAgent


class DocumentationAgent(BaseAIAgent):

    def __init__(self, llm_provider):
        super().__init__(
            agent_name="Documentation Specialist",
            role_description="Evaluates docstring completeness, type annotations, and API documentation coverage.",
            llm_provider=llm_provider
        )

    async def analyze(self, code_content: str, context: Dict[str, Any] | None = None) -> Dict[str, Any]:
        prompt = f"Documentation: Evaluate docstrings and type annotations in:\n\n{code_content[:1500]}"
        response = await self.llm.generate_completion(prompt, system_instruction=self.role_description)
        return {
            "agent_name": self.agent_name,
            "analysis": response,
            "status": "completed"
        }

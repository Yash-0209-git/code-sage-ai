from typing import Dict, Any
from backend.app.ai_agents.base_agent import BaseAIAgent


class ArchitectAgent(BaseAIAgent):

    def __init__(self, llm_provider):
        super().__init__(
            agent_name="Software Architect",
            role_description="Evaluates architectural patterns, coupling, cohesion, and SOLID principles.",
            llm_provider=llm_provider
        )

    async def analyze(self, code_content: str, context: Dict[str, Any] | None = None) -> Dict[str, Any]:
        prompt = f"Architect: Assess design patterns and SOLID principles in:\n\n{code_content[:1500]}"
        response = await self.llm.generate_completion(prompt, system_instruction=self.role_description)
        return {
            "agent_name": self.agent_name,
            "analysis": response,
            "status": "completed"
        }

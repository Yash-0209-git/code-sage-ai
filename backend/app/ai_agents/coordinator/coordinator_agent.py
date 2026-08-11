from typing import Dict, Any, List
from backend.app.ai_agents.base_agent import BaseAIAgent


class CoordinatorAgent(BaseAIAgent):

    def __init__(self, llm_provider):
        super().__init__(
            agent_name="Review Coordinator",
            role_description="Synthesizes findings from all specialized agents into a unified review report.",
            llm_provider=llm_provider
        )

    async def analyze(self, code_content: str, context: Dict[str, Any] | None = None) -> Dict[str, Any]:
        agent_reports = context.get("agent_reports", []) if context else []
        summary_inputs = "\n\n".join([f"--- {r.get('agent_name')} ---\n{r.get('analysis')}" for r in agent_reports])

        prompt = f"Coordinator: Synthesize the following agent assessments into a final report:\n\n{summary_inputs}"
        response = await self.llm.generate_completion(prompt, system_instruction=self.role_description)

        return {
            "agent_name": self.agent_name,
            "final_synthesis": response,
            "agent_count": len(agent_reports),
            "status": "completed"
        }

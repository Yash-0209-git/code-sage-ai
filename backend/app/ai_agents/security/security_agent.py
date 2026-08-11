from typing import Dict, Any
from backend.app.ai_agents.base_agent import BaseAIAgent


class SecurityAgent(BaseAIAgent):

    def __init__(self, llm_provider):
        super().__init__(
            agent_name="Security Auditor",
            role_description="Inspects code for OWASP Top 10 vulnerabilities, credential leaks, and authorization risks.",
            llm_provider=llm_provider
        )

    async def analyze(self, code_content: str, context: Dict[str, Any] | None = None) -> Dict[str, Any]:
        prompt = f"Security: Audit the following code for OWASP vulnerabilities:\n\n{code_content[:1500]}"
        response = await self.llm.generate_completion(prompt, system_instruction=self.role_description)
        return {
            "agent_name": self.agent_name,
            "analysis": response,
            "status": "completed"
        }

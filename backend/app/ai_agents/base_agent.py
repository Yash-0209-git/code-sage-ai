from abc import ABC, abstractmethod
from typing import Dict, Any, List
from backend.app.infrastructure.llm.base import BaseLLMProvider


class BaseAIAgent(ABC):

    def __init__(self, agent_name: str, role_description: str, llm_provider: BaseLLMProvider):
        self.agent_name = agent_name
        self.role_description = role_description
        self.llm = llm_provider

    @abstractmethod
    async def analyze(self, code_content: str, context: Dict[str, Any] | None = None) -> Dict[str, Any]:
        pass

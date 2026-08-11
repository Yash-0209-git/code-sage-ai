from abc import ABC, abstractmethod
from typing import Optional, Dict, Any


class BaseLLMProvider(ABC):

    @abstractmethod
    async def generate_completion(self, prompt: str, system_instruction: Optional[str] = None) -> str:
        pass

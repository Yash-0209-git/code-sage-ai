from abc import ABC, abstractmethod
from backend.app.infrastructure.knowledge.symbols.symbol_types import ParseResult


class BaseCodeParser(ABC):

    @property
    @abstractmethod
    def language(self) -> str:
        pass

    @abstractmethod
    def parse_code(self, code_content: str, file_path: str) -> ParseResult:
        pass

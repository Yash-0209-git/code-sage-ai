import re
from typing import List
from backend.app.infrastructure.knowledge.symbols.symbol_types import CodeSymbol, ParseResult, SymbolType
from backend.app.infrastructure.parser.base.base_parser import BaseCodeParser


class JavaParser(BaseCodeParser):

    @property
    def language(self) -> str:
        return "java"

    def parse_code(self, code_content: str, file_path: str) -> ParseResult:
        symbols: List[CodeSymbol] = []
        imports: List[str] = []
        lines = code_content.splitlines()

        import_regex = re.compile(r"""\bimport\s+([\w\.]+);""")
        class_regex = re.compile(r"""(?:public|protected|private)?\s*(?:static\s+)?class\s+([A-Za-z0-9_]+)""")
        method_regex = re.compile(r"""(?:public|protected|private)\s+(?:static\s+)?([\w<>,]+)\s+([A-Za-z0-9_]+)\s*\(([^)]*)\)""")

        for i, line in enumerate(lines, 1):
            line_str = line.strip()
            # Imports
            imp_match = import_regex.search(line_str)
            if imp_match:
                imp = imp_match.group(1)
                imports.append(imp)
                symbols.append(CodeSymbol(name=imp, symbol_type=SymbolType.IMPORT, file_path=file_path, start_line=i, end_line=i))

            # Classes
            cls_match = class_regex.search(line_str)
            if cls_match:
                symbols.append(CodeSymbol(name=cls_match.group(1), symbol_type=SymbolType.CLASS, file_path=file_path, start_line=i, end_line=i))

            # Methods
            m_match = method_regex.search(line_str)
            if m_match:
                ret_type = m_match.group(1)
                m_name = m_match.group(2)
                params = [p.strip() for p in m_match.group(3).split(",") if p.strip()]
                symbols.append(CodeSymbol(
                    name=m_name,
                    symbol_type=SymbolType.METHOD,
                    file_path=file_path,
                    start_line=i,
                    end_line=i,
                    return_type=ret_type,
                    parameters=params
                ))

        return ParseResult(file_path=file_path, language="java", symbols=symbols, imports=list(set(imports)))

import re
from typing import List
from backend.app.infrastructure.knowledge.symbols.symbol_types import CodeSymbol, ParseResult, SymbolType
from backend.app.infrastructure.parser.base.base_parser import BaseCodeParser


class CSharpParser(BaseCodeParser):

    @property
    def language(self) -> str:
        return "csharp"

    def parse_code(self, code_content: str, file_path: str) -> ParseResult:
        symbols: List[CodeSymbol] = []
        imports: List[str] = []
        lines = code_content.splitlines()

        using_regex = re.compile(r"""\busing\s+([\w\.]+);""")
        class_regex = re.compile(r"""(?:public|protected|private|internal)?\s*(?:static|abstract|sealed)?\s*class\s+([A-Za-z0-9_]+)""")
        method_regex = re.compile(r"""(?:public|protected|private|internal)\s+(?:static|async\s+)?([\w<>,]+)\s+([A-Za-z0-9_]+)\s*\(([^)]*)\)""")

        for i, line in enumerate(lines, 1):
            line_str = line.strip()
            u_match = using_regex.search(line_str)
            if u_match:
                imp = u_match.group(1)
                imports.append(imp)
                symbols.append(CodeSymbol(name=imp, symbol_type=SymbolType.IMPORT, file_path=file_path, start_line=i, end_line=i))

            cls_match = class_regex.search(line_str)
            if cls_match:
                symbols.append(CodeSymbol(name=cls_match.group(1), symbol_type=SymbolType.CLASS, file_path=file_path, start_line=i, end_line=i))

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

        return ParseResult(file_path=file_path, language="csharp", symbols=symbols, imports=list(set(imports)))

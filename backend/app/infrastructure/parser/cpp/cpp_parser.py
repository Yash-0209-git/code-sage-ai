import re
from typing import List
from backend.app.infrastructure.knowledge.symbols.symbol_types import CodeSymbol, ParseResult, SymbolType
from backend.app.infrastructure.parser.base.base_parser import BaseCodeParser


class CppParser(BaseCodeParser):

    @property
    def language(self) -> str:
        return "cpp"

    def parse_code(self, code_content: str, file_path: str) -> ParseResult:
        symbols: List[CodeSymbol] = []
        imports: List[str] = []
        lines = code_content.splitlines()

        include_regex = re.compile(r"""#include\s+[<"]([^">]+)[">]""")
        class_struct_regex = re.compile(r"""\b(class|struct)\s+([A-Za-z0-9_]+)""")
        func_regex = re.compile(r"""([\w:<>&]+)\s+([A-Za-z0-9_]+)\s*\(([^)]*)\)\s*\{?""")

        for i, line in enumerate(lines, 1):
            line_str = line.strip()
            inc_match = include_regex.search(line_str)
            if inc_match:
                inc = inc_match.group(1)
                imports.append(inc)
                symbols.append(CodeSymbol(name=inc, symbol_type=SymbolType.IMPORT, file_path=file_path, start_line=i, end_line=i))

            cs_match = class_struct_regex.search(line_str)
            if cs_match:
                symbols.append(CodeSymbol(name=cs_match.group(2), symbol_type=SymbolType.CLASS, file_path=file_path, start_line=i, end_line=i))

            f_match = func_regex.search(line_str)
            if f_match and not line_str.startswith("#") and "if" not in line_str and "while" not in line_str:
                ret_type = f_match.group(1)
                f_name = f_match.group(2)
                params = [p.strip() for p in f_match.group(3).split(",") if p.strip()]
                symbols.append(CodeSymbol(
                    name=f_name,
                    symbol_type=SymbolType.FUNCTION,
                    file_path=file_path,
                    start_line=i,
                    end_line=i,
                    return_type=ret_type,
                    parameters=params
                ))

        return ParseResult(file_path=file_path, language="cpp", symbols=symbols, imports=list(set(imports)))

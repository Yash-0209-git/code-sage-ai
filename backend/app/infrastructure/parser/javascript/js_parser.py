import re
from typing import List
from backend.app.infrastructure.knowledge.symbols.symbol_types import CodeSymbol, ParseResult, SymbolType
from backend.app.infrastructure.parser.base.base_parser import BaseCodeParser


class JavaScriptParser(BaseCodeParser):

    @property
    def language(self) -> str:
        return "javascript"

    def parse_code(self, code_content: str, file_path: str) -> ParseResult:
        symbols: List[CodeSymbol] = []
        imports: List[str] = []
        lines = code_content.splitlines()

        import_regex = re.compile(r"""(?:import\s+.*?\s+from\s+['"]([^'"]+)['"]|require\(['"]([^'"]+)['"]\))""")
        class_regex = re.compile(r"""(?:export\s+)?class\s+([A-Za-z0-9_]+)""")
        func_regex = re.compile(r"""(?:export\s+)?(?:async\s+)?function\s+([A-Za-z0-9_]+)\s*\(([^)]*)\)""")
        const_func_regex = re.compile(r"""(?:export\s+)?const\s+([A-Za-z0-9_]+)\s*=\s*(?:async\s*)?\(([^)]*)\)\s*=>""")

        for i, line in enumerate(lines, 1):
            line_str = line.strip()
            # Imports
            imp_match = import_regex.search(line_str)
            if imp_match:
                imp_path = imp_match.group(1) or imp_match.group(2)
                if imp_path:
                    imports.append(imp_path)
                    symbols.append(CodeSymbol(
                        name=imp_path,
                        symbol_type=SymbolType.IMPORT,
                        file_path=file_path,
                        start_line=i,
                        end_line=i
                    ))

            # Classes
            cls_match = class_regex.search(line_str)
            if cls_match:
                cls_name = cls_match.group(1)
                symbols.append(CodeSymbol(
                    name=cls_name,
                    symbol_type=SymbolType.CLASS,
                    file_path=file_path,
                    start_line=i,
                    end_line=i
                ))

            # Functions
            func_match = func_regex.search(line_str) or const_func_regex.search(line_str)
            if func_match:
                func_name = func_match.group(1)
                params_str = func_match.group(2)
                params = [p.strip() for p in params_str.split(",") if p.strip()]
                symbols.append(CodeSymbol(
                    name=func_name,
                    symbol_type=SymbolType.FUNCTION,
                    file_path=file_path,
                    start_line=i,
                    end_line=i,
                    parameters=params
                ))

        return ParseResult(
            file_path=file_path,
            language=self.language,
            symbols=symbols,
            imports=list(set(imports))
        )

import os
from typing import Any, Dict, List, Optional
from backend.app.infrastructure.github.git_service import GitService
from backend.app.infrastructure.knowledge.call_graph.graph import CallGraph
from backend.app.infrastructure.knowledge.dependency_graph.graph import DependencyGraph
from backend.app.infrastructure.knowledge.symbols.symbol_types import CodeSymbol, ParseResult
from backend.app.infrastructure.parser.cpp.cpp_parser import CppParser
from backend.app.infrastructure.parser.csharp.csharp_parser import CSharpParser
from backend.app.infrastructure.parser.java.java_parser import JavaParser
from backend.app.infrastructure.parser.javascript.js_parser import JavaScriptParser
from backend.app.infrastructure.parser.python.python_parser import PythonParser
from backend.app.infrastructure.parser.typescript.ts_parser import TypeScriptParser


class CodeIndexer:

    def __init__(self):
        self.parsers = {
            ".py": PythonParser(),
            ".js": JavaScriptParser(),
            ".jsx": JavaScriptParser(),
            ".ts": TypeScriptParser(),
            ".tsx": TypeScriptParser(),
            ".java": JavaParser(),
            ".cpp": CppParser(),
            ".hpp": CppParser(),
            ".c": CppParser(),
            ".h": CppParser(),
            ".cs": CSharpParser(),
        }

    def index_repository(self, repo_path: str) -> Dict[str, Any]:
        file_paths = GitService.scan_directory_files(repo_path)

        all_symbols: List[CodeSymbol] = []
        dep_graph = DependencyGraph()
        call_graph = CallGraph()
        parsed_files_count = 0

        for rel_file in file_paths:
            ext = os.path.splitext(rel_file)[1].lower()
            parser = self.parsers.get(ext)
            if not parser:
                continue

            try:
                content = GitService.read_file_content(repo_path, rel_file)
                result: ParseResult = parser.parse_code(content, rel_file)
                parsed_files_count += 1

                for sym in result.symbols:
                    all_symbols.append(sym)
                    if sym.calls:
                        for called in sym.calls:
                            call_graph.add_call(sym.name, called)

                for imp in result.imports:
                    dep_graph.add_dependency(rel_file, imp)
            except Exception:
                continue

        return {
            "total_files_scanned": len(file_paths),
            "files_parsed": parsed_files_count,
            "total_symbols": len(all_symbols),
            "symbols": [s.__dict__ for s in all_symbols],
            "dependency_graph": dep_graph.to_dict(),
            "call_graph": call_graph.to_dict()
        }

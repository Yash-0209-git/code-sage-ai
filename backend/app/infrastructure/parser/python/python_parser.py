import ast
from typing import List, Optional
from backend.app.infrastructure.knowledge.symbols.symbol_types import CodeSymbol, ParseResult, SymbolType
from backend.app.infrastructure.parser.base.base_parser import BaseCodeParser


class PythonASTVisitor(ast.NodeVisitor):

    def __init__(self, file_path: str):
        self.file_path = file_path
        self.symbols: List[CodeSymbol] = []
        self.imports: List[str] = []
        self.current_class: Optional[str] = None

    def visit_Import(self, node: ast.Import):
        for alias in node.names:
            self.imports.append(alias.name)
            self.symbols.append(CodeSymbol(
                name=alias.name,
                symbol_type=SymbolType.IMPORT,
                file_path=self.file_path,
                start_line=node.lineno,
                end_line=getattr(node, "end_lineno", node.lineno)
            ))
        self.generic_visit(node)

    def visit_ImportFrom(self, node: ast.ImportFrom):
        module = node.module or ""
        for alias in node.names:
            full_import = f"{module}.{alias.name}" if module else alias.name
            self.imports.append(full_import)
            self.symbols.append(CodeSymbol(
                name=full_import,
                symbol_type=SymbolType.IMPORT,
                file_path=self.file_path,
                start_line=node.lineno,
                end_line=getattr(node, "end_lineno", node.lineno)
            ))
        self.generic_visit(node)

    def visit_ClassDef(self, node: ast.ClassDef):
        docstring = ast.get_docstring(node)
        symbol = CodeSymbol(
            name=node.name,
            symbol_type=SymbolType.CLASS,
            file_path=self.file_path,
            start_line=node.lineno,
            end_line=getattr(node, "end_lineno", node.lineno),
            docstring=docstring,
            parent_symbol=self.current_class
        )
        self.symbols.append(symbol)

        prev_class = self.current_class
        self.current_class = node.name
        self.generic_visit(node)
        self.current_class = prev_class

    def visit_FunctionDef(self, node: ast.FunctionDef):
        self._handle_function_or_async(node)

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef):
        self._handle_function_or_async(node)

    def _handle_function_or_async(self, node):
        docstring = ast.get_docstring(node)
        params = [arg.arg for arg in node.args.args]
        return_type = None
        if node.returns and hasattr(node.returns, "id"):
            return_type = node.returns.id

        # Find called functions
        called_funcs = []
        for child in ast.walk(node):
            if isinstance(child, ast.Call):
                if isinstance(child.func, ast.Name):
                    called_funcs.append(child.func.id)
                elif isinstance(child.func, ast.Attribute):
                    called_funcs.append(child.func.attr)

        symbol = CodeSymbol(
            name=node.name,
            symbol_type=SymbolType.METHOD if self.current_class else SymbolType.FUNCTION,
            file_path=self.file_path,
            start_line=node.lineno,
            end_line=getattr(node, "end_lineno", node.lineno),
            docstring=docstring,
            parameters=params,
            return_type=return_type,
            parent_symbol=self.current_class,
            calls=list(set(called_funcs))
        )
        self.symbols.append(symbol)
        self.generic_visit(node)


class PythonParser(BaseCodeParser):

    @property
    def language(self) -> str:
        return "python"

    def parse_code(self, code_content: str, file_path: str) -> ParseResult:
        try:
            tree = ast.parse(code_content, filename=file_path)
            visitor = PythonASTVisitor(file_path)
            visitor.visit(tree)
            return ParseResult(
                file_path=file_path,
                language="python",
                symbols=visitor.symbols,
                imports=list(set(visitor.imports))
            )
        except SyntaxError:
            return ParseResult(file_path=file_path, language="python")

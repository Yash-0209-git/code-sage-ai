from backend.app.infrastructure.parser.javascript.js_parser import JavaScriptParser


class TypeScriptParser(JavaScriptParser):

    @property
    def language(self) -> str:
        return "typescript"

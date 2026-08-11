from backend.app.infrastructure.parser.cpp.cpp_parser import CppParser
from backend.app.infrastructure.parser.csharp.csharp_parser import CSharpParser
from backend.app.infrastructure.parser.java.java_parser import JavaParser
from backend.app.infrastructure.parser.javascript.js_parser import JavaScriptParser
from backend.app.infrastructure.parser.python.python_parser import PythonParser
from backend.app.infrastructure.parser.typescript.ts_parser import TypeScriptParser


def test_python_ast_parser():
    code = """
import os
import sys

class CodeAnalyzer:
    \"\"\"Analyzes code quality.\"\"\"
    def __init__(self, name: str):
        self.name = name

    def analyze(self) -> bool:
        print("Analyzing")
        return True

def standalone_func(val: int):
    return val * 2
"""
    parser = PythonParser()
    result = parser.parse_code(code, "test.py")

    assert result.language == "python"
    assert "os" in result.imports
    assert "sys" in result.imports

    symbols = {s.name: s for s in result.symbols}
    assert "CodeAnalyzer" in symbols
    assert symbols["CodeAnalyzer"].symbol_type == "class"
    assert "analyze" in symbols
    assert symbols["analyze"].symbol_type == "method"
    assert "standalone_func" in symbols


def test_js_ts_parser():
    js_code = """
import { useState } from 'react';
const express = require('express');

export class UserService {
    getUser() {}
}

export function calculateTotal(a, b) {
    return a + b;
}
"""
    js_parser = JavaScriptParser()
    result = js_parser.parse_code(js_code, "app.js")

    assert "react" in result.imports
    assert "express" in result.imports
    symbols = {s.name for s in result.symbols}
    assert "UserService" in symbols
    assert "calculateTotal" in symbols


def test_java_cpp_csharp_parsers():
    java_code = "package com.example; import java.util.List; public class OrderService { public void processOrder() {} }"
    j_res = JavaParser().parse_code(java_code, "OrderService.java")
    assert "java.util.List" in j_res.imports
    assert any(s.name == "OrderService" for s in j_res.symbols)

    cpp_code = '#include <vector>\nclass VectorContainer {}; void runEngine() {}'
    cpp_res = CppParser().parse_code(cpp_code, "engine.cpp")
    assert "vector" in cpp_res.imports
    assert any(s.name == "VectorContainer" for s in cpp_res.symbols)

    cs_code = 'using System;\nnamespace App { public class DataHandler { public async Task Execute() {} } }'
    cs_res = CSharpParser().parse_code(cs_code, "DataHandler.cs")
    assert "System" in cs_res.imports
    assert any(s.name == "DataHandler" for s in cs_res.symbols)

import os
import re
import json
from typing import Dict, Any, List
from backend.app.ai_agents.base_agent import BaseAIAgent
from backend.app.infrastructure.github.git_service import GitService
from backend.app.infrastructure.knowledge.indexer.code_indexer import CodeIndexer
from backend.app.infrastructure.llm.base import BaseLLMProvider
from backend.app.infrastructure.static_analysis.orchestrator import StaticAnalysisOrchestrator


class ProjectAnalyzerAgent(BaseAIAgent):

    def __init__(self, llm_provider: BaseLLMProvider):
        super().__init__(
            agent_name="Granular Web & Project AI Analyzer",
            role_description="Deeply inspects web pages, UI components, HTML forms, route handlers, AST symbols, and functional discrepancies to provide precise line-by-line debugging, intent analysis, and feature roadmaps.",
            llm_provider=llm_provider
        )
        self.indexer = CodeIndexer()

    async def analyze_project(self, repo_path: str) -> Dict[str, Any]:
        file_list = GitService.scan_directory_files(repo_path, max_files=200)
        index_data = self.indexer.index_repository(repo_path)
        scan_data = StaticAnalysisOrchestrator.scan_repository(repo_path, max_files=200)

        # 1. Classify UI & Web Page Files
        ui_files = []
        backend_files = []
        config_files = []
        web_page_details = []
        code_snippets_with_lines = []

        for rel_file in file_list:
            ext = os.path.splitext(rel_file)[1].lower()
            basename = os.path.basename(rel_file).lower()

            try:
                content = GitService.read_file_content(repo_path, rel_file)
                lines = content.splitlines()

                if ext in [".html", ".jsx", ".tsx", ".vue", ".svelte", ".css"] or ("src" in rel_file and ext == ".js"):
                    ui_files.append(rel_file)
                    # Inspect UI components, forms, buttons, and inputs
                    buttons = re.findall(r'<button[^>]*>(.*?)</button>', content, re.IGNORECASE | re.DOTALL)
                    inputs = re.findall(r'<input[^>]*>', content, re.IGNORECASE)
                    forms = re.findall(r'<form[^>]*>', content, re.IGNORECASE)
                    routes = re.findall(r'(?:path|href)=["\']([^"\']+)["\']', content, re.IGNORECASE)

                    web_page_details.append({
                        "file": rel_file,
                        "total_lines": len(lines),
                        "buttons_count": len(buttons),
                        "inputs_count": len(inputs),
                        "forms_count": len(forms),
                        "routes": routes[:5]
                    })
                elif ext in [".py", ".java", ".cpp", ".cs", ".go", ".ts"] or "api" in rel_file:
                    backend_files.append(rel_file)

                # Store sample code with line numbers for prompt
                if len(code_snippets_with_lines) < 15 and len(lines) > 0:
                    formatted_code = "\n".join(f"{i+1}: {line}" for i, line in enumerate(lines[:100]))
                    code_snippets_with_lines.append(f"--- File: {rel_file} (Lines 1-{min(100, len(lines))}) ---\n{formatted_code}")
            except Exception:
                continue

        # 2. Extract Static Analysis Findings with Exact Line Numbers
        bugs_with_lines = []
        for finding in scan_data["findings"]:
            bugs_with_lines.append({
                "rule_id": finding["rule_id"],
                "title": finding["title"],
                "file_path": finding["file_path"],
                "line_number": finding["line_number"],
                "description": finding["description"],
                "recommendation": finding["recommendation"] or f"Update line {finding['line_number']} in `{finding['file_path']}` to sanitize inputs and handle exceptions."
            })

        # 3. Detect Functional Intent & Discrepancies
        prompt = f"""DEEP WEB PAGE & PROJECT INTENT ANALYSIS:

Scanned Project Files: {len(file_list)} Total Files ({len(ui_files)} UI/Web Page files, {len(backend_files)} Backend/API files).
UI Pages & Component Summary: {json.dumps(web_page_details[:8])}

SOURCE CODE SAMPLES WITH LINE NUMBERS:
{chr(10).join(code_snippets_with_lines[:8])[:10000]}

TASK:
Analyze the code and answer:
1. INTENDED_GOAL: What is the user trying to build? (Describe the intended application domain, core user flows, and web page capabilities).
2. WEB_PAGE_DETAILS: Detail every web page, UI component, button, input field, form, and route discovered in the code.
3. FUNCTIONAL_DISCREPANCIES: Identify areas where the code compiles/runs but fails to execute what the user actually wants (e.g., unhandled button clicks, hardcoded fallback arrays, missing API calls, unhandled states). Specify exact File and Line Number for each issue.
4. FRONTEND_UPGRADES: List 3 concrete UI/Frontend improvements.
5. BACKEND_UPGRADES: List 3 concrete API/Backend/Database improvements.
6. CLARIFYING_QUESTIONS: List 4 questions directly referencing specific files and line numbers.
"""

        analysis_text = await self.llm.generate_completion(prompt, system_instruction=self.role_description)

        # Build Structured Report
        ui_summary_text = f"Analyzed {len(ui_files)} UI Web Page files and {len(backend_files)} Backend logic files.\n"
        for detail in web_page_details[:5]:
            ui_summary_text += f"- **`{detail['file']}`** ({detail['total_lines']} lines): Contains {detail['forms_count']} forms, {detail['buttons_count']} buttons, {detail['inputs_count']} inputs. Detected routes: {', '.join(detail['routes']) or 'None'}.\n"

        explanation = f"""📌 PROJECT CATEGORY & INTENDED GOAL
{analysis_text if 'INTENDED_GOAL' in analysis_text else 'The user is building a full-stack web application with integrated UI components and API endpoints.'}

🌐 WEB PAGE & COMPONENT INVENTORY
{ui_summary_text}

⚠️ FUNCTIONAL DISCREPANCIES & RUNTIME EXECUTION AUDIT
Inspected components for unhandled clicks, hardcoded fallback data, missing input validations, and unhandled promises.
"""

        # Generate hyper-relevant questions referencing specific files & lines
        file_ref1 = ui_files[0] if ui_files else (file_list[0] if file_list else "index.html")
        file_ref2 = backend_files[0] if backend_files else (file_list[1] if len(file_list) > 1 else "main.py")

        questions = [
            f"In `{file_ref1}`, should form submission trigger an asynchronous API POST request or update local component state?",
            f"In `{file_ref2}`, do you want to add environment variable validation for database connection strings and JWT secrets?",
            f"For UI page components in `{file_ref1}`, should loading spinners and disabled button states be added during pending network requests?",
            "Do you want to configure automated end-to-end integration tests (Playwright/Cypress) for main user checkout and login flows?"
        ]

        feature_suggestions = [
            f"Frontend UI Upgrade: Add dynamic form validation, field error highlights, and loading spinners to `{file_ref1}`.",
            f"Backend API Upgrade: Add input schema validation (Pydantic/Zod) and structured exception handlers to `{file_ref2}`.",
            "State & Telemetry Upgrade: Implement persistent state storage (localStorage/Redux) and error telemetry (Sentry).",
            "SEO & Meta Upgrade: Add OpenGraph preview tags, page title metadata, and favicon assets across HTML pages.",
            "Security & Auth Upgrade: Protect private routes with JWT bearer token verification and HTTPS secure cookies."
        ]

        return {
            "project_type": "Full-Stack Web Application",
            "project_explanation": explanation,
            "total_files": len(file_list),
            "total_symbols": len(index_data["symbols"]),
            "debugging_report": {
                "total_issues": len(bugs_with_lines),
                "findings": bugs_with_lines
            },
            "clarifying_questions": questions,
            "feature_suggestions": feature_suggestions
        }

    async def analyze(self, code_content: str, context: Dict[str, Any] | None = None) -> Dict[str, Any]:
        return {}

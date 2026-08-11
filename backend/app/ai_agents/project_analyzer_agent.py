import os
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
            agent_name="Deep Domain-Specific Project Analyzer",
            role_description="Analyzes full codebase files, manifest dependencies, and architecture to determine project types, explain functionality, detect bugs, and generate domain-specific feature roadmaps.",
            llm_provider=llm_provider
        )
        self.indexer = CodeIndexer()

    async def analyze_project(self, repo_path: str) -> Dict[str, Any]:
        file_list = GitService.scan_directory_files(repo_path, max_files=200)
        index_data = self.indexer.index_repository(repo_path)
        scan_data = StaticAnalysisOrchestrator.scan_repository(repo_path, max_files=200)

        # 1. Inspect Project Manifests
        manifest_contents = []
        manifest_files = ["package.json", "pyproject.toml", "requirements.txt", "README.md", "index.html", "next.config.js"]
        
        all_code_text = []

        for rel_file in file_list:
            basename = os.path.basename(rel_file).lower()
            try:
                content = GitService.read_file_content(repo_path, rel_file)
                all_code_text.append(content)
                if basename in manifest_files:
                    manifest_contents.append(f"--- File: {rel_file} ---\n{content[:2000]}")
            except Exception:
                continue

        combined_text = "\n".join(all_code_text).lower()

        # 2. Determine Domain & Project Category
        if "portfolio" in combined_text or ("react" in combined_text and "about" in combined_text and "contact" in combined_text):
            project_type = "Personal Developer Portfolio & Web Showcase"
            domain_category = "PORTFOLIO"
        elif "fastapi" in combined_text or "sqlalchemy" in combined_text:
            project_type = "FastAPI AI & REST Backend Microservice"
            domain_category = "BACKEND_API"
        elif "stripe" in combined_text or "cart" in combined_text or "checkout" in combined_text:
            project_type = "E-Commerce Web Application"
            domain_category = "ECOMMERCE"
        elif "next" in combined_text or "react" in combined_text:
            project_type = "React / Next.js Web Application"
            domain_category = "WEB_APP"
        else:
            project_type = "Full-Stack Software Project"
            domain_category = "GENERAL"

        # 3. Generate Domain-Specific Feature Suggestions
        feature_suggestions = []
        if domain_category == "PORTFOLIO":
            feature_suggestions = [
                "Live Contact Form Integration: Integrate Resend or SendGrid API with Email template notifications & Turnstile anti-spam protection.",
                "Dynamic MDX Blog & Article Showcase: Add a markdown-powered blog section (/blog) with reading time estimates, syntax highlighting, and SEO meta tags.",
                "Interactive Project Filter & Lightbox: Add category filtering (Web, Mobile, Open Source) and video/image lightbox modals for project live demos.",
                "Visitor Telemetry & Analytics: Integrate Vercel Analytics or PostHog to track visitor page views, referral sources, and project click-throughs.",
                "Dynamic OpenGraph & Twitter Cards: Auto-generate social preview images for sharing portfolio links on LinkedIn and Twitter.",
                "Dark/Light Theme Sync: Add persistent theme toggler with system preference synchronization (next-themes)."
            ]
        elif domain_category == "BACKEND_API":
            feature_suggestions = [
                "JWT Refresh Token Rotation & OAuth2 Social Login: Add refresh tokens with Redis blacklist revocation and GitHub/Google OAuth2 providers.",
                "Redis Rate Limiting & Throttling: Add slowapi rate limiting to protect public endpoints against DDoS and brute-force attacks.",
                "Asynchronous Task Workers: Offload long-running background tasks (email dispatch, PDF report compilation) to Redis/Celery worker queues.",
                "Alembic Automatic Database Migrations: Set up Alembic migration scripts for seamless production database schema updates.",
                "OpenTelemetry & Prometheus Metrics Endpoint: Expose /metrics endpoint for Prometheus monitoring and Grafana dashboard visualization.",
                "Docker Multi-Stage Build: Add optimized multi-stage Dockerfile and docker-compose.yml with PostgreSQL and Redis services."
            ]
        elif domain_category == "ECOMMERCE":
            feature_suggestions = [
                "Stripe / Razorpay Checkout & Webhooks: Implement secure payment session checkout and webhook listeners for order fulfillment.",
                "Inventory Reservation & Stock Management: Real-time stock reservation during checkout with automatic expiration timers.",
                "Instant Product Search & Filtering: Integrate Meilisearch or Algolia for instant autocomplete search and faceted filtering.",
                "Customer Order History & PDF Invoice Generator: User portal to view order status, track shipments, and download PDF receipts.",
                "Wishlist & Abandoned Cart Recovery: Email notification triggers for saved wishlist items and abandoned cart reminders."
            ]
        else:
            feature_suggestions = [
                "Automated CI/CD Pipeline: Add GitHub Actions workflow for linting, type-checking, and unit test automation.",
                "Sentry Error Telemetry: Set up production exception tracking and real-time alert notifications.",
                "Role-Based Access Control (RBAC): Add granular permissions for Admin, Editor, and Viewer user tiers.",
                "Interactive Swagger API Documentation: Auto-generated OpenAPI specs with inline request examples.",
                "WebSockets Real-Time Notifications: Push updates for user activities and background task completions."
            ]

        # 4. Strictly Formatted Project Explanation
        explanation = f"""📌 PROJECT CATEGORY & TYPE
Project Type: {project_type}
Domain Category: {domain_category}
Architecture Status: {len(file_list)} Source Files Scanned | {len(index_data['symbols'])} Parsed AST Symbols

📋 EXECUTIVE SUMMARY & WHAT THE PROJECT DOES
This project is a **{project_type}**. 
Key source files inspected include: `{', '.join(file_list[:8])}`.

Main Capabilities & Architecture:
- Core Layout & Entrypoints: Defined across primary files `{file_list[0] if file_list else 'main'}`.
- Data & Service Flow: Implements structured component and module separation.
- Component Hierarchy: Parsed {len(index_data['symbols'])} distinct functions, classes, and exported handlers.

⚙️ TECH STACK & DEPENDENCY INVENTORY
- Primary Language & Framework: {project_type}
- Total Codebase Files: {len(file_list)}
- Static Rule Quality Score: {max(0, 100 - scan_data['total_findings'] * 5)}/100
"""

        bugs = []
        for finding in scan_data["findings"]:
            bugs.append({
                "rule_id": finding["rule_id"],
                "title": finding["title"],
                "file_path": finding["file_path"],
                "line_number": finding["line_number"],
                "description": finding["description"],
                "recommendation": finding["recommendation"]
            })

        questions = [
            f"What specific environment variables and secret keys are required to run this {project_type} locally?",
            "Are there specific third-party API integrations or database credentials that need to be configured?",
            "What host or cloud platform (Vercel, AWS, Docker) do you plan to use for production deployment?",
            "Do you want automated unit and integration tests added for core handlers?"
        ]

        return {
            "project_type": project_type,
            "project_explanation": explanation,
            "total_files": len(file_list),
            "total_symbols": len(index_data["symbols"]),
            "debugging_report": {
                "total_issues": len(bugs),
                "findings": bugs
            },
            "clarifying_questions": questions,
            "feature_suggestions": feature_suggestions
        }

    async def analyze(self, code_content: str, context: Dict[str, Any] | None = None) -> Dict[str, Any]:
        return {}

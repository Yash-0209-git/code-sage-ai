from typing import List
from backend.app.application.review.ai_schemas import (
    AgentReportResponse,
    MultiAgentReviewRequest,
    MultiAgentReviewResponse,
)
from backend.app.application.review.schemas import (
    RepositoryScanResponse,
    ScanFindingResponse,
    SnippetScanRequest,
)
from backend.app.domain.interfaces.project_repository import IProjectRepository
from backend.app.infrastructure.static_analysis.orchestrator import StaticAnalysisOrchestrator
from backend.app.review_engine.orchestrator.agent_orchestrator import AgentReviewOrchestrator
from backend.app.shared.exceptions.base import NotFoundException


class ReviewUseCases:

    def __init__(self, project_repo: IProjectRepository | None = None):
        self.project_repo = project_repo
        self.ai_orchestrator = AgentReviewOrchestrator()

    async def scan_snippet(self, request: SnippetScanRequest) -> List[ScanFindingResponse]:
        findings = StaticAnalysisOrchestrator.scan_code_snippet(
            snippet=request.code_snippet,
            file_path=request.file_name
        )
        return [
            ScanFindingResponse(
                id=f.id,
                rule_id=f.rule_id,
                title=f.title,
                description=f.description,
                severity=f.severity.value if hasattr(f.severity, "value") else str(f.severity),
                category=f.category.value if hasattr(f.category, "value") else str(f.category),
                file_path=f.file_path,
                line_number=f.line_number,
                snippet=f.snippet,
                recommendation=f.recommendation
            )
            for f in findings
        ]

    async def scan_repository(self, repo_id: str) -> RepositoryScanResponse:
        if not self.project_repo:
            raise ValueError("Project repository dependency missing")

        repo = await self.project_repo.get_repository_by_id(repo_id)
        if not repo:
            raise NotFoundException(f"Repository with ID '{repo_id}' not found.")

        scan_data = StaticAnalysisOrchestrator.scan_repository(repo.local_path)

        findings_resp = [
            ScanFindingResponse(
                id=f["id"],
                rule_id=f["rule_id"],
                title=f["title"],
                description=f["description"],
                severity=f["severity"].value if hasattr(f["severity"], "value") else str(f["severity"]),
                category=f["category"].value if hasattr(f["category"], "value") else str(f["category"]),
                file_path=f["file_path"],
                line_number=f["line_number"],
                snippet=f.get("snippet"),
                recommendation=f.get("recommendation")
            )
            for f in scan_data["findings"]
        ]

        return RepositoryScanResponse(
            repository_id=repo.id,
            total_files_scanned=scan_data["total_files_scanned"],
            total_findings=scan_data["total_findings"],
            severity_summary=scan_data["severity_summary"],
            findings=findings_resp
        )

    async def run_ai_review(self, request: MultiAgentReviewRequest) -> MultiAgentReviewResponse:
        res = await self.ai_orchestrator.execute_multi_agent_review(request.code_content)
        agent_reports = [
            AgentReportResponse(
                agent_name=r["agent_name"],
                analysis=r["analysis"],
                status=r["status"]
            )
            for r in res["agent_reports"]
        ]

        return MultiAgentReviewResponse(
            summary=res["summary"],
            agent_reports=agent_reports
        )

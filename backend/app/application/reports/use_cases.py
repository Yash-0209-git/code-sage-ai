import json
import os
from datetime import datetime, timezone
from backend.app.application.reports.schemas import ReportExportRequest, ReportExportResponse
from backend.app.domain.interfaces.project_repository import IProjectRepository
from backend.app.infrastructure.static_analysis.orchestrator import StaticAnalysisOrchestrator
from backend.app.shared.exceptions.base import NotFoundException


class ReportUseCases:

    def __init__(self, project_repo: IProjectRepository):
        self.project_repo = project_repo

    async def export_report(self, request: ReportExportRequest) -> ReportExportResponse:
        repo = await self.project_repo.get_repository_by_id(request.repository_id)
        if not repo:
            raise NotFoundException(f"Repository with ID '{request.repository_id}' not found.")

        scan_data = StaticAnalysisOrchestrator.scan_repository(repo.local_path)
        output_dir = r"c:\Users\Yashwanth\code-sage-ai\backend\generated_reports"
        os.makedirs(output_dir, exist_ok=True)

        timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        filename = f"report_{repo.name}_{timestamp}.{request.format.lower()}"
        file_path = os.path.join(output_dir, filename)

        if request.format.lower() == "json":
            report_content = json.dumps({
                "repository": repo.name,
                "scan_time": str(datetime.now(timezone.utc)),
                "findings_summary": scan_data["severity_summary"],
                "total_findings": scan_data["total_findings"],
                "findings": scan_data["findings"]
            }, indent=2)
        else:
            report_content = f"# Security Audit & Code Review Report for {repo.name}\n\n"
            report_content += f"**Date**: {datetime.now(timezone.utc)}\n"
            report_content += f"**Files Scanned**: {scan_data['total_files_scanned']}\n"
            report_content += f"**Total Findings**: {scan_data['total_findings']}\n\n"
            report_content += "## Findings Summary\n"
            for k, v in scan_data["severity_summary"].items():
                report_content += f"- **{k}**: {v}\n"

        with open(file_path, "w", encoding="utf-8") as f:
            f.write(report_content)

        return ReportExportResponse(
            repository_id=repo.id,
            format=request.format,
            file_path=file_path,
            download_url=f"/static/reports/{filename}"
        )

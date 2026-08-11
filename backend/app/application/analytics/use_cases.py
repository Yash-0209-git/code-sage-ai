import os
from typing import Dict
from backend.app.application.analytics.schemas import ProjectAnalyticsResponse
from backend.app.domain.interfaces.project_repository import IProjectRepository
from backend.app.infrastructure.github.git_service import GitService
from backend.app.infrastructure.knowledge.indexer.code_indexer import CodeIndexer
from backend.app.shared.exceptions.base import NotFoundException


class AnalyticsUseCases:

    def __init__(self, project_repo: IProjectRepository):
        self.project_repo = project_repo
        self.indexer = CodeIndexer()

    async def get_project_analytics(self, project_id: str) -> ProjectAnalyticsResponse:
        project = await self.project_repo.get_project_by_id(project_id)
        if not project:
            raise NotFoundException(f"Project with ID '{project_id}' not found.")

        repos = await self.project_repo.get_repositories_by_project(project_id)

        total_files = 0
        total_symbols = 0
        lang_breakdown: Dict[str, int] = {}

        for r in repos:
            files = GitService.scan_directory_files(r.local_path)
            total_files += len(files)
            for f in files:
                ext = os.path.splitext(f)[1].lower() or "other"
                lang_breakdown[ext] = lang_breakdown.get(ext, 0) + 1

            idx_data = self.indexer.index_repository(r.local_path)
            total_symbols += idx_data["total_symbols"]

        health_score = max(50, min(95, 100 - (total_files // 20)))

        return ProjectAnalyticsResponse(
            project_id=project.id,
            project_name=project.name,
            health_score=health_score,
            tech_debt_rating="A" if health_score > 80 else "B",
            security_posture="STRONG" if health_score > 75 else "MODERATE",
            total_repositories=len(repos),
            total_files=total_files,
            total_symbols=total_symbols,
            language_breakdown=lang_breakdown
        )

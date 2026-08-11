from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from backend.app.api.dependencies.auth import get_current_user
from backend.app.application.reports.schemas import ReportExportRequest, ReportExportResponse
from backend.app.application.reports.use_cases import ReportUseCases
from backend.app.domain.entities.user import UserEntity
from backend.app.infrastructure.database.repositories.project_repository import ProjectRepository
from backend.app.infrastructure.database.session import get_db
from backend.app.shared.exceptions.base import DomainException, create_http_exception

router = APIRouter(prefix="/reports", tags=["Audit & Review Reports"])


@router.post("/export", response_model=ReportExportResponse, status_code=status.HTTP_200_OK)
async def export_report(
    request: ReportExportRequest,
    _: UserEntity = Depends(get_current_user),
    session: AsyncSession = Depends(get_db)
):
    project_repo = ProjectRepository(session)
    use_cases = ReportUseCases(project_repo)
    try:
        return await use_cases.export_report(request)
    except DomainException as exc:
        raise create_http_exception(exc)

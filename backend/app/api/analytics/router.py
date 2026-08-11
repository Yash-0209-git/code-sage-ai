from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from backend.app.api.dependencies.auth import get_current_user
from backend.app.application.analytics.schemas import ProjectAnalyticsResponse
from backend.app.application.analytics.use_cases import AnalyticsUseCases
from backend.app.domain.entities.user import UserEntity
from backend.app.infrastructure.database.repositories.project_repository import ProjectRepository
from backend.app.infrastructure.database.session import get_db
from backend.app.shared.exceptions.base import DomainException, create_http_exception

router = APIRouter(prefix="/analytics", tags=["Code Analytics Engine"])


@router.get("/projects/{project_id}", response_model=ProjectAnalyticsResponse, status_code=status.HTTP_200_OK)
async def get_project_analytics(
    project_id: str,
    _: UserEntity = Depends(get_current_user),
    session: AsyncSession = Depends(get_db)
):
    project_repo = ProjectRepository(session)
    use_cases = AnalyticsUseCases(project_repo)
    try:
        return await use_cases.get_project_analytics(project_id)
    except DomainException as exc:
        raise create_http_exception(exc)

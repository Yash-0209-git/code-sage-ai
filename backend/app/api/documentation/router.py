from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from backend.app.api.dependencies.auth import get_current_user
from backend.app.application.documentation.schemas import DocGenerateRequest, DocGenerateResponse
from backend.app.application.documentation.use_cases import DocumentationUseCases
from backend.app.domain.entities.user import UserEntity
from backend.app.infrastructure.database.repositories.project_repository import ProjectRepository
from backend.app.infrastructure.database.session import get_db
from backend.app.shared.exceptions.base import DomainException, create_http_exception

router = APIRouter(prefix="/documentation", tags=["Automated Documentation"])


@router.post("/generate", response_model=DocGenerateResponse, status_code=status.HTTP_200_OK)
async def generate_docs(
    request: DocGenerateRequest,
    _: UserEntity = Depends(get_current_user),
    session: AsyncSession = Depends(get_db)
):
    project_repo = ProjectRepository(session)
    use_cases = DocumentationUseCases(project_repo)
    try:
        return await use_cases.generate_docs(request)
    except DomainException as exc:
        raise create_http_exception(exc)

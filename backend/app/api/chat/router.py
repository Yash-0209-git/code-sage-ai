from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from backend.app.api.dependencies.auth import get_current_user
from backend.app.application.chat.schemas import ChatQueryRequest, ChatQueryResponse
from backend.app.application.chat.use_cases import ChatUseCases
from backend.app.domain.entities.user import UserEntity
from backend.app.infrastructure.database.repositories.project_repository import ProjectRepository
from backend.app.infrastructure.database.session import get_db

router = APIRouter(prefix="/chat", tags=["Codebase Chat & RAG Q&A"])


@router.post("/query", response_model=ChatQueryResponse, status_code=status.HTTP_200_OK)
async def query_codebase(
    request: ChatQueryRequest,
    _: UserEntity = Depends(get_current_user),
    session: AsyncSession = Depends(get_db)
):
    project_repo = ProjectRepository(session)
    use_cases = ChatUseCases(project_repo)
    return await use_cases.query_codebase(request)

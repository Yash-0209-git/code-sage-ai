from typing import List
from fastapi import APIRouter, Depends, File, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession
from backend.app.api.dependencies.auth import get_current_user
from backend.app.application.projects.schemas import (
    CreateProjectRequest,
    CreateRepositoryRequest,
    IndexingResultResponse,
    ProjectResponse,
    RepositoryResponse,
)
from backend.app.application.projects.upload_schemas import (
    DebugQueryRequest,
    DebugQueryResponse,
    ZipUploadResponse,
)
from backend.app.application.projects.use_cases import ProjectUseCases
from backend.app.application.review.schemas import RepositoryScanResponse
from backend.app.application.review.use_cases import ReviewUseCases
from backend.app.domain.entities.user import UserEntity
from backend.app.infrastructure.database.repositories.project_repository import ProjectRepository
from backend.app.infrastructure.database.session import get_db
from backend.app.shared.exceptions.base import DomainException, create_http_exception

router = APIRouter(prefix="/projects", tags=["Projects & Codebase Management"])


def get_project_use_cases(session: AsyncSession = Depends(get_db)) -> ProjectUseCases:
    repo = ProjectRepository(session)
    return ProjectUseCases(repo)


def get_review_use_cases(session: AsyncSession = Depends(get_db)) -> ReviewUseCases:
    repo = ProjectRepository(session)
    return ReviewUseCases(repo)


@router.post("/upload-zip", response_model=ZipUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_zip_project(
    file: UploadFile = File(...),
    current_user: UserEntity = Depends(get_current_user),
    use_cases: ProjectUseCases = Depends(get_project_use_cases)
):
    try:
        contents = await file.read()
        return await use_cases.upload_and_analyze_zip_project(
            owner_id=current_user.id,
            zip_bytes=contents,
            filename=file.filename or "project.zip"
        )
    except DomainException as exc:
        raise create_http_exception(exc)


@router.post("/{project_id}/debug", response_model=DebugQueryResponse)
async def debug_project_question(
    project_id: str,
    request: DebugQueryRequest,
    _: UserEntity = Depends(get_current_user),
    use_cases: ProjectUseCases = Depends(get_project_use_cases)
):
    try:
        return await use_cases.debug_project_question(project_id, request)
    except DomainException as exc:
        raise create_http_exception(exc)


@router.post("", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
async def create_project(
    request: CreateProjectRequest,
    current_user: UserEntity = Depends(get_current_user),
    use_cases: ProjectUseCases = Depends(get_project_use_cases)
):
    try:
        return await use_cases.create_project(current_user.id, request)
    except DomainException as exc:
        raise create_http_exception(exc)


@router.get("", response_model=List[ProjectResponse])
async def list_projects(
    current_user: UserEntity = Depends(get_current_user),
    use_cases: ProjectUseCases = Depends(get_project_use_cases)
):
    return await use_cases.list_user_projects(current_user.id)


@router.post("/repositories", response_model=RepositoryResponse, status_code=status.HTTP_201_CREATED)
async def add_repository(
    request: CreateRepositoryRequest,
    _: UserEntity = Depends(get_current_user),
    use_cases: ProjectUseCases = Depends(get_project_use_cases)
):
    try:
        return await use_cases.add_repository(request)
    except DomainException as exc:
        raise create_http_exception(exc)


@router.post("/repositories/{repo_id}/index", response_model=IndexingResultResponse)
async def index_repository(
    repo_id: str,
    _: UserEntity = Depends(get_current_user),
    use_cases: ProjectUseCases = Depends(get_project_use_cases)
):
    try:
        return await use_cases.index_repository(repo_id)
    except DomainException as exc:
        raise create_http_exception(exc)


@router.post("/repositories/{repo_id}/scan", response_model=RepositoryScanResponse)
async def scan_repository(
    repo_id: str,
    _: UserEntity = Depends(get_current_user),
    use_cases: ReviewUseCases = Depends(get_review_use_cases)
):
    try:
        return await use_cases.scan_repository(repo_id)
    except DomainException as exc:
        raise create_http_exception(exc)

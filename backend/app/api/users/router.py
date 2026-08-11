from typing import List
from fastapi import APIRouter, Depends, Query
from backend.app.api.dependencies.auth import get_current_user, get_user_repository, require_role
from backend.app.application.auth.schemas import UserResponse
from backend.app.application.users.use_cases import UserUseCases
from backend.app.domain.entities.user import UserEntity
from backend.app.infrastructure.database.repositories.user_repository import UserRepository
from backend.app.shared.exceptions.base import DomainException, create_http_exception

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("", response_model=List[UserResponse])
async def list_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    user_repo: UserRepository = Depends(get_user_repository),
    _: UserEntity = Depends(require_role(["admin"]))
):
    use_cases = UserUseCases(user_repo)
    return await use_cases.list_users(skip=skip, limit=limit)


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: str,
    user_repo: UserRepository = Depends(get_user_repository),
    _: UserEntity = Depends(get_current_user)
):
    use_cases = UserUseCases(user_repo)
    try:
        return await use_cases.get_user_by_id(user_id)
    except DomainException as exc:
        raise create_http_exception(exc)

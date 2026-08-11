from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordRequestForm
from backend.app.api.dependencies.auth import get_current_user, get_user_repository
from backend.app.application.auth.schemas import TokenResponse, UserLoginRequest, UserRegisterRequest, UserResponse
from backend.app.application.auth.use_cases import AuthUseCases
from backend.app.domain.entities.user import UserEntity
from backend.app.infrastructure.database.repositories.user_repository import UserRepository
from backend.app.shared.exceptions.base import DomainException, create_http_exception

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def register(
    request: UserRegisterRequest,
    user_repo: UserRepository = Depends(get_user_repository)
):
    use_cases = AuthUseCases(user_repo)
    try:
        return await use_cases.register(request)
    except DomainException as exc:
        raise create_http_exception(exc)


@router.post("/login", response_model=TokenResponse)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    user_repo: UserRepository = Depends(get_user_repository)
):
    use_cases = AuthUseCases(user_repo)
    try:
        request = UserLoginRequest(
            email_or_username=form_data.username,
            password=form_data.password
        )
        return await use_cases.login(request)
    except DomainException as exc:
        raise create_http_exception(exc)


@router.get("/me", response_model=UserResponse)
async def get_me(current_user: UserEntity = Depends(get_current_user)):
    return UserResponse.model_validate(current_user)

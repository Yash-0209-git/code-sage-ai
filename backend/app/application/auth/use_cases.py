import uuid
from backend.app.application.auth.schemas import TokenResponse, UserLoginRequest, UserRegisterRequest, UserResponse
from backend.app.domain.entities.user import UserEntity
from backend.app.domain.interfaces.user_repository import IUserRepository
from backend.app.shared.exceptions.base import AlreadyExistsException, InvalidCredentialsException
from backend.app.shared.security.security import create_access_token, hash_password, verify_password


class AuthUseCases:

    def __init__(self, user_repo: IUserRepository):
        self.user_repo = user_repo

    async def register(self, request: UserRegisterRequest) -> TokenResponse:
        existing_email = await self.user_repo.get_by_email(request.email)
        if existing_email:
            raise AlreadyExistsException(f"User with email '{request.email}' already exists.")

        existing_username = await self.user_repo.get_by_username(request.username)
        if existing_username:
            raise AlreadyExistsException(f"User with username '{request.username}' already exists.")

        new_user = UserEntity(
            id=str(uuid.uuid4()),
            email=request.email,
            username=request.username,
            hashed_password=hash_password(request.password),
            full_name=request.full_name,
            role="user",
            is_active=True
        )

        saved_user = await self.user_repo.create(new_user)
        access_token = create_access_token(data={"sub": saved_user.id, "email": saved_user.email, "role": saved_user.role})

        return TokenResponse(
            access_token=access_token,
            token_type="bearer",
            user=UserResponse.model_validate(saved_user)
        )

    async def login(self, request: UserLoginRequest) -> TokenResponse:
        user = await self.user_repo.get_by_email(request.email_or_username)
        if not user:
            user = await self.user_repo.get_by_username(request.email_or_username)

        if not user or not verify_password(request.password, user.hashed_password):
            raise InvalidCredentialsException("Invalid email/username or password.")

        if not user.is_active:
            raise InvalidCredentialsException("User account is inactive.")

        access_token = create_access_token(data={"sub": user.id, "email": user.email, "role": user.role})

        return TokenResponse(
            access_token=access_token,
            token_type="bearer",
            user=UserResponse.model_validate(user)
        )

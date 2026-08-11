from typing import List
from backend.app.application.auth.schemas import UserResponse
from backend.app.domain.interfaces.user_repository import IUserRepository
from backend.app.shared.exceptions.base import NotFoundException


class UserUseCases:

    def __init__(self, user_repo: IUserRepository):
        self.user_repo = user_repo

    async def get_user_by_id(self, user_id: str) -> UserResponse:
        user = await self.user_repo.get_by_id(user_id)
        if not user:
            raise NotFoundException(f"User with ID '{user_id}' not found.")
        return UserResponse.model_validate(user)

    async def list_users(self, skip: int = 0, limit: int = 100) -> List[UserResponse]:
        users = await self.user_repo.get_all(skip=skip, limit=limit)
        return [UserResponse.model_validate(u) for u in users]

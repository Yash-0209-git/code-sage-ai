from abc import ABC, abstractmethod
from typing import Optional, List
from backend.app.domain.entities.user import UserEntity


class IUserRepository(ABC):

    @abstractmethod
    async def create(self, user: UserEntity) -> UserEntity:
        pass

    @abstractmethod
    async def get_by_id(self, user_id: str) -> Optional[UserEntity]:
        pass

    @abstractmethod
    async def get_by_email(self, email: str) -> Optional[UserEntity]:
        pass

    @abstractmethod
    async def get_by_username(self, username: str) -> Optional[UserEntity]:
        pass

    @abstractmethod
    async def get_all(self, skip: int = 0, limit: int = 100) -> List[UserEntity]:
        pass

    @abstractmethod
    async def update(self, user: UserEntity) -> UserEntity:
        pass

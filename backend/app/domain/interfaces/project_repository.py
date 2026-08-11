from abc import ABC, abstractmethod
from typing import Optional, List
from backend.app.domain.entities.project import ProjectEntity
from backend.app.domain.entities.repository import RepositoryEntity


class IProjectRepository(ABC):

    @abstractmethod
    async def create_project(self, project: ProjectEntity) -> ProjectEntity:
        pass

    @abstractmethod
    async def get_project_by_id(self, project_id: str) -> Optional[ProjectEntity]:
        pass

    @abstractmethod
    async def get_projects_by_owner(self, owner_id: str) -> List[ProjectEntity]:
        pass

    @abstractmethod
    async def create_repository(self, repository: RepositoryEntity) -> RepositoryEntity:
        pass

    @abstractmethod
    async def get_repository_by_id(self, repo_id: str) -> Optional[RepositoryEntity]:
        pass

    @abstractmethod
    async def get_repositories_by_project(self, project_id: str) -> List[RepositoryEntity]:
        pass

    @abstractmethod
    async def update_repository(self, repository: RepositoryEntity) -> RepositoryEntity:
        pass

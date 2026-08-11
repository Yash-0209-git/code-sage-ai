from typing import Optional, List
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from backend.app.domain.entities.project import ProjectEntity
from backend.app.domain.entities.repository import RepositoryEntity
from backend.app.domain.interfaces.project_repository import IProjectRepository
from backend.app.infrastructure.database.models.project_model import ProjectModel, RepositoryModel


class ProjectRepository(IProjectRepository):

    def __init__(self, session: AsyncSession):
        self.session = session

    def _to_project_entity(self, model: ProjectModel) -> ProjectEntity:
        return ProjectEntity(
            id=model.id,
            owner_id=model.owner_id,
            name=model.name,
            description=model.description,
            created_at=model.created_at,
            updated_at=model.updated_at
        )

    def _to_repo_entity(self, model: RepositoryModel) -> RepositoryEntity:
        return RepositoryEntity(
            id=model.id,
            project_id=model.project_id,
            name=model.name,
            local_path=model.local_path,
            url=model.url,
            default_branch=model.default_branch,
            language=model.language,
            is_indexed=model.is_indexed,
            last_indexed_at=model.last_indexed_at,
            created_at=model.created_at,
            updated_at=model.updated_at
        )

    async def create_project(self, project: ProjectEntity) -> ProjectEntity:
        model = ProjectModel(
            id=project.id,
            owner_id=project.owner_id,
            name=project.name,
            description=project.description
        )
        self.session.add(model)
        await self.session.flush()
        return self._to_project_entity(model)

    async def get_project_by_id(self, project_id: str) -> Optional[ProjectEntity]:
        stmt = select(ProjectModel).where(ProjectModel.id == project_id)
        res = await self.session.execute(stmt)
        model = res.scalar_one_or_none()
        return self._to_project_entity(model) if model else None

    async def get_projects_by_owner(self, owner_id: str) -> List[ProjectEntity]:
        stmt = select(ProjectModel).where(ProjectModel.owner_id == owner_id)
        res = await self.session.execute(stmt)
        models = res.scalars().all()
        return [self._to_project_entity(m) for m in models]

    async def create_repository(self, repository: RepositoryEntity) -> RepositoryEntity:
        model = RepositoryModel(
            id=repository.id,
            project_id=repository.project_id,
            name=repository.name,
            local_path=repository.local_path,
            url=repository.url,
            default_branch=repository.default_branch,
            language=repository.language,
            is_indexed=repository.is_indexed,
            last_indexed_at=repository.last_indexed_at
        )
        self.session.add(model)
        await self.session.flush()
        return self._to_repo_entity(model)

    async def get_repository_by_id(self, repo_id: str) -> Optional[RepositoryEntity]:
        stmt = select(RepositoryModel).where(RepositoryModel.id == repo_id)
        res = await self.session.execute(stmt)
        model = res.scalar_one_or_none()
        return self._to_repo_entity(model) if model else None

    async def get_repositories_by_project(self, project_id: str) -> List[RepositoryEntity]:
        stmt = select(RepositoryModel).where(RepositoryModel.project_id == project_id)
        res = await self.session.execute(stmt)
        models = res.scalars().all()
        return [self._to_repo_entity(m) for m in models]

    async def update_repository(self, repository: RepositoryEntity) -> RepositoryEntity:
        stmt = select(RepositoryModel).where(RepositoryModel.id == repository.id)
        res = await self.session.execute(stmt)
        model = res.scalar_one_or_none()
        if not model:
            raise ValueError("Repository not found")
        
        model.name = repository.name
        model.local_path = repository.local_path
        model.url = repository.url
        model.default_branch = repository.default_branch
        model.language = repository.language
        model.is_indexed = repository.is_indexed
        model.last_indexed_at = repository.last_indexed_at
        
        await self.session.flush()
        return self._to_repo_entity(model)

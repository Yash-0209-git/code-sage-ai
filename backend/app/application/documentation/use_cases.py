from backend.app.application.documentation.schemas import DocGenerateRequest, DocGenerateResponse
from backend.app.domain.interfaces.project_repository import IProjectRepository
from backend.app.infrastructure.knowledge.indexer.code_indexer import CodeIndexer
from backend.app.infrastructure.llm.client import LLMClient
from backend.app.shared.exceptions.base import NotFoundException


class DocumentationUseCases:

    def __init__(self, project_repo: IProjectRepository):
        self.project_repo = project_repo
        self.indexer = CodeIndexer()
        self.llm = LLMClient()

    async def generate_docs(self, request: DocGenerateRequest) -> DocGenerateResponse:
        repo = await self.project_repo.get_repository_by_id(request.repository_id)
        if not repo:
            raise NotFoundException(f"Repository with ID '{request.repository_id}' not found.")

        index_data = self.indexer.index_repository(repo.local_path)

        prompt = f"Generate {request.doc_type.upper()} for repository '{repo.name}'. Total files: {index_data['total_files_scanned']}, Total symbols: {index_data['total_symbols']}."
        content = await self.llm.generate_completion(prompt, system_instruction="You are a technical documentation specialist auto-generating comprehensive software documentation.")

        return DocGenerateResponse(
            repository_id=repo.id,
            doc_type=request.doc_type,
            generated_content=content
        )

from typing import List
from backend.app.application.chat.schemas import ChatQueryRequest, ChatQueryResponse, SourceContextDTO
from backend.app.domain.interfaces.project_repository import IProjectRepository
from backend.app.infrastructure.embeddings.chunker import CodeChunker
from backend.app.infrastructure.github.git_service import GitService
from backend.app.infrastructure.llm.client import LLMClient
from backend.app.infrastructure.vectorstore.in_memory_store import InMemoryVectorStore


class ChatUseCases:

    def __init__(self, project_repo: IProjectRepository | None = None):
        self.project_repo = project_repo
        self.vector_store = InMemoryVectorStore()
        self.llm = LLMClient()

    async def query_codebase(self, request: ChatQueryRequest) -> ChatQueryResponse:
        sources: List[SourceContextDTO] = []
        context_str = ""

        if request.repository_id and self.project_repo:
            repo = await self.project_repo.get_repository_by_id(request.repository_id)
            if repo:
                files = GitService.scan_directory_files(repo.local_path, max_files=50)
                for f in files:
                    try:
                        content = GitService.read_file_content(repo.local_path, f)
                        chunks = CodeChunker.chunk_file(f, content)
                        for c in chunks:
                            self.vector_store.add_chunk(c)
                    except Exception:
                        continue

                results = self.vector_store.search(request.query, top_k=3)
                for chunk, score in results:
                    sources.append(SourceContextDTO(
                        file_path=chunk.file_path,
                        start_line=chunk.start_line,
                        end_line=chunk.end_line,
                        snippet=chunk.content[:200]
                    ))
                context_str = "\n\n".join([f"File: {s.file_path}\n{s.snippet}" for s in sources])

        prompt = f"Codebase Chat Query: '{request.query}'\n\nRetrieved Code Context:\n{context_str or 'No repository context provided.'}"
        answer = await self.llm.generate_completion(prompt, system_instruction="You are an expert AI software developer answering questions about codebase architecture and code snippet logic.")

        return ChatQueryResponse(
            answer=answer,
            sources=sources
        )

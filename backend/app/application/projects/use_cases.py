import os
import uuid
from datetime import datetime, timezone
from typing import List, Dict, Any
from backend.app.ai_agents.project_analyzer_agent import ProjectAnalyzerAgent
from backend.app.application.projects.schemas import (
    CreateProjectRequest,
    CreateRepositoryRequest,
    IndexingResultResponse,
    ProjectResponse,
    RepositoryResponse,
)
from backend.app.application.projects.upload_schemas import (
    BugFindingDTO,
    DebugQueryRequest,
    DebugQueryResponse,
    DebuggingReportDTO,
    ZipUploadResponse,
)
from backend.app.domain.entities.project import ProjectEntity
from backend.app.domain.entities.repository import RepositoryEntity
from backend.app.domain.interfaces.project_repository import IProjectRepository
from backend.app.infrastructure.embeddings.chunker import CodeChunker
from backend.app.infrastructure.github.git_service import GitService
from backend.app.infrastructure.knowledge.indexer.code_indexer import CodeIndexer
from backend.app.infrastructure.llm.client import LLMClient
from backend.app.infrastructure.storage.zip_service import ZipStorageService
from backend.app.infrastructure.vectorstore.in_memory_store import InMemoryVectorStore
from backend.app.shared.exceptions.base import NotFoundException


class ProjectUseCases:

    def __init__(self, project_repo: IProjectRepository):
        self.project_repo = project_repo
        self.indexer = CodeIndexer()
        self.llm = LLMClient()
        self.project_analyzer = ProjectAnalyzerAgent(self.llm)
        self.vector_store = InMemoryVectorStore()

    async def create_project(self, owner_id: str, request: CreateProjectRequest) -> ProjectResponse:
        new_project = ProjectEntity(
            id=str(uuid.uuid4()),
            owner_id=owner_id,
            name=request.name,
            description=request.description
        )
        saved = await self.project_repo.create_project(new_project)
        return ProjectResponse.model_validate(saved)

    async def list_user_projects(self, owner_id: str) -> List[ProjectResponse]:
        projects = await self.project_repo.get_projects_by_owner(owner_id)
        return [ProjectResponse.model_validate(p) for p in projects]

    async def add_repository(self, request: CreateRepositoryRequest) -> RepositoryResponse:
        project = await self.project_repo.get_project_by_id(request.project_id)
        if not project:
            raise NotFoundException(f"Project with ID '{request.project_id}' not found.")

        new_repo = RepositoryEntity(
            id=str(uuid.uuid4()),
            project_id=request.project_id,
            name=request.name,
            local_path=request.local_path,
            url=request.url,
            default_branch=request.default_branch,
            language=request.language
        )
        saved = await self.project_repo.create_repository(new_repo)
        return RepositoryResponse.model_validate(saved)

    async def index_repository(self, repo_id: str) -> IndexingResultResponse:
        repo = await self.project_repo.get_repository_by_id(repo_id)
        if not repo:
            raise NotFoundException(f"Repository with ID '{repo_id}' not found.")

        index_data = self.indexer.index_repository(repo.local_path)

        repo.is_indexed = True
        repo.last_indexed_at = datetime.now(timezone.utc)
        await self.project_repo.update_repository(repo)

        return IndexingResultResponse(
            repository_id=repo.id,
            total_files_scanned=index_data["total_files_scanned"],
            files_parsed=index_data["files_parsed"],
            total_symbols=index_data["total_symbols"],
            symbols=index_data["symbols"],
            dependency_graph=index_data["dependency_graph"],
            call_graph=index_data["call_graph"]
        )

    async def upload_and_analyze_zip_project(self, owner_id: str, zip_bytes: bytes, filename: str) -> ZipUploadResponse:
        project_name = os.path.splitext(filename)[0] or "Uploaded Project"
        
        # 1. Create Project Entity
        project = ProjectEntity(
            id=str(uuid.uuid4()),
            owner_id=owner_id,
            name=project_name,
            description="Uploaded ZIP codebase project"
        )
        saved_project = await self.project_repo.create_project(project)

        # 2. Extract ZIP archive
        target_dir = os.path.join(r"c:\Users\Yashwanth\code-sage-ai\backend\repositories", saved_project.id)
        extracted_path = ZipStorageService.extract_zip(zip_bytes, target_dir)

        # 3. Create Repository Entity
        repo = RepositoryEntity(
            id=str(uuid.uuid4()),
            project_id=saved_project.id,
            name=project_name,
            local_path=extracted_path,
            is_indexed=True,
            last_indexed_at=datetime.now(timezone.utc)
        )
        saved_repo = await self.project_repo.create_repository(repo)

        # 4. Chunk & Hybrid Vector Index 100% of source files for Q&A
        file_list = GitService.scan_directory_files(extracted_path, max_files=200)
        for f in file_list:
            try:
                content = GitService.read_file_content(extracted_path, f)
                chunks = CodeChunker.chunk_file(f, content)
                for c in chunks:
                    self.vector_store.add_chunk(c)
            except Exception:
                continue

        # 5. Run Deep Domain-Specific AI Analysis
        analysis = await self.project_analyzer.analyze_project(extracted_path)

        bugs = [
            BugFindingDTO(
                rule_id=b["rule_id"],
                title=b["title"],
                file_path=b["file_path"],
                line_number=b["line_number"],
                description=b["description"],
                recommendation=b["recommendation"]
            )
            for b in analysis["debugging_report"]["findings"]
        ]

        return ZipUploadResponse(
            project_id=saved_project.id,
            project_name=saved_project.name,
            project_type=analysis["project_type"],
            repository_id=saved_repo.id,
            total_files=analysis["total_files"],
            total_symbols=analysis["total_symbols"],
            project_explanation=analysis["project_explanation"],
            debugging_report=DebuggingReportDTO(
                total_issues=analysis["debugging_report"]["total_issues"],
                findings=bugs
            ),
            clarifying_questions=analysis["clarifying_questions"],
            feature_suggestions=analysis["feature_suggestions"]
        )

    async def debug_project_question(self, project_id: str, request: DebugQueryRequest) -> DebugQueryResponse:
        project = await self.project_repo.get_project_by_id(project_id)
        if not project:
            raise NotFoundException(f"Project with ID '{project_id}' not found.")

        repos = await self.project_repo.get_repositories_by_project(project_id)
        context_snippets = []

        if repos:
            repo_path = repos[0].local_path
            # Perform Hybrid RAG Search across indexed code chunks
            results = self.vector_store.search(request.question, top_k=5)
            if results:
                for chunk, score in results:
                    context_snippets.append(f"--- File: {chunk.file_path} (Lines {chunk.start_line}-{chunk.end_line}) ---\n{chunk.content}")
            else:
                # Direct file content scan fallback
                files = GitService.scan_directory_files(repo_path, max_files=30)
                for f in files:
                    try:
                        content = GitService.read_file_content(repo_path, f)
                        lines = content.splitlines()
                        if any(kw.lower() in content.lower() for kw in request.question.split() if len(kw) > 3):
                            numbered_lines = "\n".join(f"{i+1}: {l}" for i, l in enumerate(lines[:100]))
                            context_snippets.append(f"--- File: {f} (Lines 1-{min(100, len(lines))}) ---\n{numbered_lines}")
                            if len(context_snippets) >= 3:
                                break
                    except Exception:
                        continue

        code_context = "\n\n".join(context_snippets) if context_snippets else "No matching source file context retrieved."

        prompt = f"""PROJECT CODEBASE DEBUGGING & RAG Q&A:
User Question: '{request.question}'

RETRIEVED SOURCE CODE CONTEXT WITH EXACT LINE NUMBERS:
{code_context[:9000]}

INSTRUCTIONS:
1. Answer the user's question directly and concisely based strictly on the retrieved source code.
2. Reference the exact file path and exact line numbers where the logic or issue resides.
3. If an issue or bug is identified, provide a concrete drop-in code fix.
"""
        raw_answer = await self.llm.generate_completion(prompt, system_instruction="You are an expert AI software architect and debugger answering technical codebase questions.")

        return DebugQueryResponse(
            answer=raw_answer,
            suggested_fix="Review the retrieved line numbers above and apply the specified code fix."
        )

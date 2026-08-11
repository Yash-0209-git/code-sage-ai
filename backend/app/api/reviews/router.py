from typing import List
from fastapi import APIRouter, Depends, status
from backend.app.api.dependencies.auth import get_current_user
from backend.app.application.review.ai_schemas import MultiAgentReviewRequest, MultiAgentReviewResponse
from backend.app.application.review.schemas import ScanFindingResponse, SnippetScanRequest
from backend.app.application.review.use_cases import ReviewUseCases
from backend.app.domain.entities.user import UserEntity

router = APIRouter(prefix="/reviews", tags=["Reviews & Static Analysis"])


@router.post("/scan-snippet", response_model=List[ScanFindingResponse], status_code=status.HTTP_200_OK)
async def scan_snippet(
    request: SnippetScanRequest,
    _: UserEntity = Depends(get_current_user)
):
    use_cases = ReviewUseCases()
    return await use_cases.scan_snippet(request)


@router.post("/ai-review", response_model=MultiAgentReviewResponse, status_code=status.HTTP_200_OK)
async def run_ai_review(
    request: MultiAgentReviewRequest,
    _: UserEntity = Depends(get_current_user)
):
    use_cases = ReviewUseCases()
    return await use_cases.run_ai_review(request)

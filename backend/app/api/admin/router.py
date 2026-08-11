from fastapi import APIRouter, Depends
from backend.app.api.dependencies.auth import require_role
from backend.app.domain.entities.user import UserEntity
from backend.app.shared.config.settings import settings

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.get("/stats")
async def get_admin_stats(current_user: UserEntity = Depends(require_role(["admin"]))):
    return {
        "system": settings.APP_NAME,
        "environment": settings.ENV,
        "admin_user": current_user.email,
        "status": "operational"
    }

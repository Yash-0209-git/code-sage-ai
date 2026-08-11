from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.app.api.admin.router import router as admin_router
from backend.app.api.analytics.router import router as analytics_router
from backend.app.api.auth.router import router as auth_router
from backend.app.api.chat.router import router as chat_router
from backend.app.api.documentation.router import router as documentation_router
from backend.app.api.health.router import router as health_router
from backend.app.api.projects.router import router as projects_router
from backend.app.api.reports.router import router as reports_router
from backend.app.api.reviews.router import router as reviews_router
from backend.app.api.users.router import router as users_router
from backend.app.lifespan import lifespan
from backend.app.shared.config.settings import settings

app = FastAPI(
    title=settings.APP_NAME,
    description="Autonomous Multi-Agent AI Code Review, Static Analysis & Knowledge Engine API",
    version="0.1.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount API Routers under /api/v1
api_prefix = "/api/v1"
app.include_router(health_router, prefix=api_prefix)
app.include_router(auth_router, prefix=api_prefix)
app.include_router(users_router, prefix=api_prefix)
app.include_router(projects_router, prefix=api_prefix)
app.include_router(reviews_router, prefix=api_prefix)
app.include_router(chat_router, prefix=api_prefix)
app.include_router(documentation_router, prefix=api_prefix)
app.include_router(reports_router, prefix=api_prefix)
app.include_router(analytics_router, prefix=api_prefix)
app.include_router(admin_router, prefix=api_prefix)


@app.get("/")
async def root():
    return {
        "name": settings.APP_NAME,
        "version": "0.1.0",
        "docs": "/docs",
        "health": f"{api_prefix}/health"
    }
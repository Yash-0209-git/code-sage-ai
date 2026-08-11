from contextlib import asynccontextmanager
from fastapi import FastAPI
from backend.app.infrastructure.database.base import Base
from backend.app.infrastructure.database.session import engine
from backend.app.shared.logger.logging import logger


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Initializing Database tables...")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Database initialization complete.")

    yield

    logger.info("Closing Database Engine connections...")
    await engine.dispose()
    logger.info("Database Engine disposed cleanly.")

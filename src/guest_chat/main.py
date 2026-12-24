from fastapi import FastAPI

from guest_chat.api.health import router as health_router
from guest_chat.api.messages import router as messages_router
from guest_chat.config import Settings


def create_app(settings: Settings | None = None) -> FastAPI:
    """Create and configure the FastAPI application."""

    if settings is None:
        settings = Settings()

    app = FastAPI(
        title="Guest Chat API",
        description="AI-powered guest communication platform for hospitality.",
        version="0.1.0",
    )

    app.state.settings = settings

    app.include_router(health_router)
    app.include_router(messages_router, prefix="/api/v1")

    return app

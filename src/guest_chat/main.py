from fastapi import FastAPI

from guest_chat.api.health import router as health_router
from guest_chat.api.messages import router as messages_router
from guest_chat.api.middleware.request_context import RequestContextMiddleware
from guest_chat.application.services.ingestion import MessageIngestionService
from guest_chat.config import Settings
from guest_chat.core.logging import configure_logging
from guest_chat.infrastructure.channels.web import WebChannelAdapter
from guest_chat.infrastructure.deduplication.memory import (
    InMemoryMessageDeduplicator,
)


def create_app(settings: Settings | None = None) -> FastAPI:
    """Create and configure the FastAPI application."""

    configure_logging()
    if settings is None:
        settings = Settings()

    app = FastAPI(
        title="Guest Chat API",
        description="AI-powered guest communication platform for hospitality.",
        version="0.1.0",
    )

    app.state.settings = settings

    app.add_middleware(RequestContextMiddleware)

    app.state.ingestion_service = MessageIngestionService(
        channel=WebChannelAdapter(),
        deduplicator=InMemoryMessageDeduplicator(),
    )

    app.include_router(health_router)
    app.include_router(messages_router, prefix="/api/v1")

    return app

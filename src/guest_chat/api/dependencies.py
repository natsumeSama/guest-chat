from typing import cast

from fastapi import Request

from guest_chat.application.services.ingestion import MessageIngestionService


def get_message_ingestion_service(
    request: Request,
) -> MessageIngestionService:
    """Retrieve the application-scoped ingestion service."""

    return cast(
        MessageIngestionService,
        request.app.state.ingestion_service,
    )

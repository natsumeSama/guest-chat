from guest_chat.application.services.ingestion import MessageIngestionService
from guest_chat.infrastructure.channels.web import WebChannelAdapter


def get_message_ingestion_service() -> MessageIngestionService:
    """Build the ingestion service for the simulated web channel."""

    return MessageIngestionService(
        channel=WebChannelAdapter(),
    )

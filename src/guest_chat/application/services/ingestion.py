from dataclasses import dataclass

from guest_chat.application.ports.channels import InboundChannel
from guest_chat.application.ports.deduplication import MessageDeduplicator
from guest_chat.domain.messages import IncomingMessage


@dataclass(frozen=True, slots=True)
class IngestionResult:
    """Outcome of an incoming message ingestion."""

    message: IncomingMessage
    is_duplicate: bool


class MessageIngestionService:
    """Coordinate incoming message processing."""

    def __init__(
        self,
        channel: InboundChannel,
        deduplicator: MessageDeduplicator,
    ) -> None:
        self._channel = channel
        self._deduplicator = deduplicator

    def ingest(self, payload: dict[str, object]) -> IngestionResult:
        """Normalize and deduplicate incoming messages."""

        message = self._channel.normalize(payload)

        registered = self._deduplicator.register(message)

        return IngestionResult(
            message=message,
            is_duplicate=not registered,
        )

from guest_chat.application.ports.channels import InboundChannel
from guest_chat.domain.messages import IncomingMessage


class MessageIngestionService:
    """Coordinate incoming message processing."""

    def __init__(self, channel: InboundChannel) -> None:
        self._channel = channel

    def ingest(self, payload: dict[str, object]) -> IncomingMessage:
        """Normalize an incoming message."""

        message = self._channel.normalize(payload)

        return message

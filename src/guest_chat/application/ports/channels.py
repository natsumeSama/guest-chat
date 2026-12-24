from typing import Protocol

from guest_chat.domain.messages import IncomingMessage


class InboundChannel(Protocol):
    """Contract for normalizing incoming channel messages."""

    def normalize(self, payload: dict[str, object]) -> IncomingMessage:
        """Convert a platform-specific payload into a domain message."""
        ...

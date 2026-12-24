from typing import Protocol

from guest_chat.domain.messages import IncomingMessage


class MessageDeduplicator(Protocol):
    """Contract for detecting repeated incoming messages."""

    def register(self, message: IncomingMessage) -> bool:
        """Return True when the message is registered for the first time."""
        ...

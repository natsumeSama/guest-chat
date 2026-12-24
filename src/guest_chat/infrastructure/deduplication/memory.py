from threading import Lock

from cachetools import TTLCache

from guest_chat.domain.enums import Channel
from guest_chat.domain.messages import IncomingMessage

type MessageKey = tuple[Channel, str, str, str]


class InMemoryMessageDeduplicator:
    """Process-local duplicate detection with bounded memory usage."""

    def __init__(
        self,
        max_size: int = 10_000,
        ttl_seconds: int = 3600,
    ) -> None:
        self._cache: TTLCache[MessageKey, bool] = TTLCache(
            maxsize=max_size,
            ttl=ttl_seconds,
        )
        self._lock = Lock()

    def register(self, message: IncomingMessage) -> bool:
        key: MessageKey = (
            message.channel,
            message.external_conversation_id,
            message.external_sender_id,
            message.external_message_id,
        )

        with self._lock:
            if key in self._cache:
                return False

            self._cache[key] = True
            return True

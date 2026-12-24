from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime

import pytest

from guest_chat.domain.enums import Channel
from guest_chat.domain.messages import IncomingMessage
from guest_chat.infrastructure.deduplication.memory import (
    InMemoryMessageDeduplicator,
)


@pytest.fixture
def deduplicator() -> InMemoryMessageDeduplicator:
    return InMemoryMessageDeduplicator()


@pytest.fixture
def message() -> IncomingMessage:
    return IncomingMessage(
        external_message_id="msg_001",
        external_conversation_id="conv_001",
        external_sender_id="sender_001",
        channel=Channel.WEB,
        content="What time is check-in?",
        sent_at=datetime.now(UTC),
    )


def test_first_message_accepted(
    deduplicator: InMemoryMessageDeduplicator,
    message: IncomingMessage,
) -> None:
    assert deduplicator.register(message) is True


def test_duplicate_rejected(
    deduplicator: InMemoryMessageDeduplicator,
    message: IncomingMessage,
) -> None:
    assert deduplicator.register(message) is True
    assert deduplicator.register(message) is False


def test_same_content_different_message_id(
    deduplicator: InMemoryMessageDeduplicator,
    message: IncomingMessage,
) -> None:
    second_message = message.model_copy(update={"external_message_id": "msg_002"})

    assert deduplicator.register(message) is True
    assert deduplicator.register(second_message) is True


def test_same_id_different_channel(
    deduplicator: InMemoryMessageDeduplicator,
    message: IncomingMessage,
) -> None:
    second_message = message.model_copy(update={"channel": Channel.WHATSAPP})

    assert deduplicator.register(message) is True
    assert deduplicator.register(second_message) is True


def test_same_id_different_conversation(
    deduplicator: InMemoryMessageDeduplicator,
    message: IncomingMessage,
) -> None:
    second_message = message.model_copy(update={"external_conversation_id": "conv_002"})

    assert deduplicator.register(message) is True
    assert deduplicator.register(second_message) is True


def test_concurrent_duplicate_registration(
    deduplicator: InMemoryMessageDeduplicator,
    message: IncomingMessage,
) -> None:
    with ThreadPoolExecutor(max_workers=10) as executor:
        results = list(executor.map(deduplicator.register, [message] * 100))

    assert results.count(True) == 1
    assert results.count(False) == 99

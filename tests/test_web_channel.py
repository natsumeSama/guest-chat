from datetime import UTC, datetime

import pytest
from pydantic import ValidationError

from guest_chat.application.ports.channels import InboundChannel
from guest_chat.domain.enums import Channel
from guest_chat.infrastructure.channels.web import WebChannelAdapter


@pytest.fixture
def adapter() -> InboundChannel:
    return WebChannelAdapter()


@pytest.fixture
def web_payload() -> dict[str, object]:
    return {
        "message_id": "msg_001",
        "conversation_id": "conv_001",
        "sender_id": "sender_001",
        "text": "What time is check-in?",
        "timestamp": "2026-12-24T12:00:00Z",
    }


def test_normalize_web_message(
    adapter: InboundChannel,
    web_payload: dict[str, object],
) -> None:
    message = adapter.normalize(web_payload)

    assert message.external_message_id == "msg_001"
    assert message.external_conversation_id == "conv_001"
    assert message.external_sender_id == "sender_001"
    assert message.channel == Channel.WEB
    assert message.content == "What time is check-in?"
    assert message.sent_at == datetime(2026, 12, 24, 12, 0, tzinfo=UTC)


@pytest.mark.parametrize(
    "field",
    ["message_id", "conversation_id", "sender_id", "text", "timestamp"],
)
def test_missing_required_field(
    adapter: InboundChannel,
    web_payload: dict[str, object],
    field: str,
) -> None:
    del web_payload[field]

    with pytest.raises(ValidationError):
        adapter.normalize(web_payload)


@pytest.mark.parametrize(
    "field",
    ["channel", "property_id", "organization_id", "reservation_id"],
)
def test_reject_unexpected_fields(
    adapter: InboundChannel,
    web_payload: dict[str, object],
    field: str,
) -> None:
    web_payload[field] = "unauthorized_value"

    with pytest.raises(ValidationError):
        adapter.normalize(web_payload)


def test_invalid_timestamp(
    adapter: InboundChannel,
    web_payload: dict[str, object],
) -> None:
    web_payload["timestamp"] = "invalid-date"

    with pytest.raises(ValidationError):
        adapter.normalize(web_payload)


def test_empty_message(
    adapter: InboundChannel,
    web_payload: dict[str, object],
) -> None:
    web_payload["text"] = "   "

    with pytest.raises(ValidationError):
        adapter.normalize(web_payload)

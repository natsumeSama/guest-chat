from datetime import UTC, datetime
from uuid import uuid4

import pytest
from pydantic import ValidationError

from guest_chat.domain.enums import Channel, GuestStage, MessageStatus
from guest_chat.domain.messages import (
    IncomingMessage,
    MessageContext,
    OutgoingMessage,
)


@pytest.fixture
def valid_message() -> dict[str, object]:
    return {
        "external_message_id": "msg_001",
        "external_conversation_id": "conv_001",
        "external_sender_id": "sender_001",
        "channel": "web",
        "content": "What time is check-in?",
        "sent_at": datetime.now(UTC),
    }


def test_valid_incoming_message(valid_message: dict[str, object]) -> None:
    message = IncomingMessage.model_validate(valid_message)

    assert message.channel == Channel.WEB
    assert message.content == "What time is check-in?"


@pytest.mark.parametrize("content", ["", "   ", "a" * 10_001])
def test_invalid_content(
    valid_message: dict[str, object],
    content: str,
) -> None:
    valid_message["content"] = content

    with pytest.raises(ValidationError):
        IncomingMessage.model_validate(valid_message)


def test_invalid_channel(valid_message: dict[str, object]) -> None:
    valid_message["channel"] = "unknown"

    with pytest.raises(ValidationError):
        IncomingMessage.model_validate(valid_message)


def test_naive_datetime_rejected(valid_message: dict[str, object]) -> None:
    valid_message["sent_at"] = datetime(2026, 12, 24, 12, 0)

    with pytest.raises(ValidationError):
        IncomingMessage.model_validate(valid_message)


@pytest.mark.parametrize(
    "field",
    ["property_id", "organization_id", "reservation_id", "guest_id", "guest_stage"],
)
def test_reject_injected_context(
    valid_message: dict[str, object],
    field: str,
) -> None:
    valid_message[field] = str(uuid4())

    with pytest.raises(ValidationError):
        IncomingMessage.model_validate(valid_message)


def test_inquiry_without_reservation() -> None:
    context = MessageContext(
        organization_id=uuid4(),
        property_id=uuid4(),
        guest_stage=GuestStage.INQUIRY,
    )

    assert context.reservation_id is None


def test_inquiry_with_reservation_rejected() -> None:
    with pytest.raises(ValidationError):
        MessageContext(
            organization_id=uuid4(),
            property_id=uuid4(),
            reservation_id=uuid4(),
            guest_stage=GuestStage.INQUIRY,
        )


def test_valid_in_stay_context() -> None:
    context = MessageContext(
        organization_id=uuid4(),
        property_id=uuid4(),
        guest_id=uuid4(),
        reservation_id=uuid4(),
        guest_stage=GuestStage.IN_STAY,
    )

    assert context.guest_stage == GuestStage.IN_STAY


@pytest.mark.parametrize(
    "stage",
    [
        GuestStage.PRE_ARRIVAL,
        GuestStage.IN_STAY,
        GuestStage.POST_STAY,
        GuestStage.CANCELLED,
    ],
)
def test_reservation_required(stage: GuestStage) -> None:
    with pytest.raises(ValidationError):
        MessageContext(
            organization_id=uuid4(),
            property_id=uuid4(),
            guest_id=uuid4(),
            guest_stage=stage,
        )


def test_outgoing_message_defaults_to_draft() -> None:
    message = OutgoingMessage(
        conversation_id=uuid4(),
        content="Check-in starts at 3 pm.",
    )

    assert message.status == MessageStatus.DRAFT

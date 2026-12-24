from typing import Self
from uuid import UUID, uuid4

from pydantic import (
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    model_validator,
)

from guest_chat.domain.enums import Channel, GuestStage, MessageStatus


class IncomingMessage(BaseModel):
    """Normalized message received from a communication channel."""

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        str_strip_whitespace=True,
    )

    external_message_id: str = Field(min_length=1, max_length=255)
    external_conversation_id: str = Field(min_length=1, max_length=255)
    external_sender_id: str = Field(min_length=1, max_length=255)

    channel: Channel
    content: str = Field(min_length=1, max_length=10_000)
    sent_at: AwareDatetime


class MessageContext(BaseModel):
    """Trusted context resolved internally by the backend."""

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
    )

    organization_id: UUID
    property_id: UUID

    guest_id: UUID | None = None
    reservation_id: UUID | None = None

    guest_stage: GuestStage

    @model_validator(mode="after")
    def validate_reservation_context(self) -> Self:
        if self.guest_stage == GuestStage.INQUIRY:
            if self.reservation_id is not None:
                raise ValueError("An inquiry cannot have a reservation ID")

        elif self.reservation_id is None or self.guest_id is None:
            raise ValueError("Reservation-related stages require a guest and reservation ID")

        return self


class OutgoingMessage(BaseModel):
    """Proposed or processed outgoing message."""

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        str_strip_whitespace=True,
    )

    message_id: UUID = Field(default_factory=uuid4)
    conversation_id: UUID

    content: str = Field(min_length=1, max_length=10_000)

    status: MessageStatus = MessageStatus.DRAFT

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field

from guest_chat.domain.enums import Channel
from guest_chat.domain.messages import IncomingMessage


class WebMessagePayload(BaseModel):
    """Expected payload from the simulated web channel."""

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        str_strip_whitespace=True,
    )

    message_id: str = Field(min_length=1, max_length=255)
    conversation_id: str = Field(min_length=1, max_length=255)
    sender_id: str = Field(min_length=1, max_length=255)

    text: str = Field(min_length=1, max_length=10_000)
    timestamp: AwareDatetime


class WebChannelAdapter:
    """Normalize web messages into domain messages."""

    def normalize(self, payload: dict[str, object]) -> IncomingMessage:
        web_message = WebMessagePayload.model_validate(payload)

        return IncomingMessage(
            external_message_id=web_message.message_id,
            external_conversation_id=web_message.conversation_id,
            external_sender_id=web_message.sender_id,
            channel=Channel.WEB,
            content=web_message.text,
            sent_at=web_message.timestamp,
        )

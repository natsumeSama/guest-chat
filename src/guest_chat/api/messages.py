from typing import Annotated, Literal

from fastapi import APIRouter, Depends, status
from pydantic import BaseModel

from guest_chat.api.dependencies import get_message_ingestion_service
from guest_chat.application.services.ingestion import MessageIngestionService
from guest_chat.domain.enums import Channel
from guest_chat.infrastructure.channels.web import WebMessagePayload

router = APIRouter(
    prefix="/messages",
    tags=["Messages"],
)


class MessageAcknowledgement(BaseModel):
    """Acknowledgement of a normalized incoming message."""

    external_message_id: str
    channel: Channel
    status: Literal["received"] = "received"


IngestionService = Annotated[
    MessageIngestionService,
    Depends(get_message_ingestion_service),
]


@router.post(
    "",
    response_model=MessageAcknowledgement,
    status_code=status.HTTP_200_OK,
)
async def receive_message(
    payload: WebMessagePayload,
    service: IngestionService,
) -> MessageAcknowledgement:
    """Receive and normalize a simulated guest message."""

    message = service.ingest(payload.model_dump())

    return MessageAcknowledgement(
        external_message_id=message.external_message_id,
        channel=message.channel,
    )

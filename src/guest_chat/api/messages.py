from typing import Annotated, Literal

from fastapi import APIRouter, Depends, status
from pydantic import BaseModel

from guest_chat.api.dependencies import get_message_ingestion_service
from guest_chat.application.services.ingestion import MessageIngestionService
from guest_chat.domain.enums import Channel
from guest_chat.infrastructure.channels.web import WebMessagePayload

import structlog

logger = structlog.get_logger(__name__)

router = APIRouter(
    prefix="/messages",
    tags=["Messages"],
)


class MessageAcknowledgement(BaseModel):
    """Acknowledgement of an incoming message."""

    external_message_id: str
    channel: Channel
    status: Literal["received", "duplicate"]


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
    """Receive, normalize and deduplicate guest messages."""

    result = service.ingest(payload.model_dump())

    acknowledgement = MessageAcknowledgement(
        external_message_id=result.message.external_message_id,
        channel=result.message.channel,
        status="duplicate" if result.is_duplicate else "received",
    )

    logger.info(
        "message.ingested",
        channel=acknowledgement.channel.value,
        status=acknowledgement.status,
    )

    return acknowledgement

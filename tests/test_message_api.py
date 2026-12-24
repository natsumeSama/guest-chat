from collections.abc import AsyncIterator

import pytest
from httpx import ASGITransport, AsyncClient

from guest_chat.config import Settings
from guest_chat.main import create_app


@pytest.fixture
async def client() -> AsyncIterator[AsyncClient]:
    settings = Settings(
        profile="test",
        allow_cloud=False,
    )

    app = create_app(settings=settings)

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as client:
        yield client


@pytest.fixture
def valid_payload() -> dict[str, object]:
    return {
        "message_id": "msg_001",
        "conversation_id": "conv_001",
        "sender_id": "sender_001",
        "text": "What is the Wi-Fi password?",
        "timestamp": "2026-12-24T12:00:00Z",
    }


async def test_receive_message(
    client: AsyncClient,
    valid_payload: dict[str, object],
) -> None:
    response = await client.post(
        "/api/v1/messages",
        json=valid_payload,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "received"
    assert data["external_message_id"] == "msg_001"
    assert data["channel"] == "web"


async def test_reject_empty_message(
    client: AsyncClient,
    valid_payload: dict[str, object],
) -> None:
    valid_payload["text"] = "   "

    response = await client.post(
        "/api/v1/messages",
        json=valid_payload,
    )

    assert response.status_code == 422


@pytest.mark.parametrize(
    "field",
    [
        "property_id",
        "organization_id",
        "reservation_id",
        "guest_id",
        "channel",
    ],
)
async def test_reject_context_injection(
    client: AsyncClient,
    valid_payload: dict[str, object],
    field: str,
) -> None:
    valid_payload[field] = "unauthorized_value"

    response = await client.post(
        "/api/v1/messages",
        json=valid_payload,
    )

    assert response.status_code == 422


async def test_reject_missing_fields(client: AsyncClient) -> None:
    response = await client.post(
        "/api/v1/messages",
        json={},
    )

    assert response.status_code == 422

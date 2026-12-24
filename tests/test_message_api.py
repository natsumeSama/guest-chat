import json
from collections.abc import AsyncIterator
from uuid import UUID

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


async def test_duplicate_message(
    client: AsyncClient,
    valid_payload: dict[str, object],
) -> None:
    first = await client.post("/api/v1/messages", json=valid_payload)
    second = await client.post("/api/v1/messages", json=valid_payload)

    assert first.status_code == 200
    assert second.status_code == 200

    assert first.json()["status"] == "received"
    assert second.json()["status"] == "duplicate"


async def test_different_messages_accepted(
    client: AsyncClient,
    valid_payload: dict[str, object],
) -> None:
    first = await client.post("/api/v1/messages", json=valid_payload)

    valid_payload["message_id"] = "msg_002"

    second = await client.post("/api/v1/messages", json=valid_payload)

    assert first.json()["status"] == "received"
    assert second.json()["status"] == "received"


async def test_duplicate_different_conversation(
    client: AsyncClient,
    valid_payload: dict[str, object],
) -> None:
    first = await client.post("/api/v1/messages", json=valid_payload)

    valid_payload["conversation_id"] = "conv_002"

    second = await client.post("/api/v1/messages", json=valid_payload)

    assert first.json()["status"] == "received"
    assert second.json()["status"] == "received"


async def test_request_id_present(
    client: AsyncClient,
    valid_payload: dict[str, object],
) -> None:
    response = await client.post(
        "/api/v1/messages",
        json=valid_payload,
    )

    assert "X-Request-ID" in response.headers
    assert UUID(response.headers["X-Request-ID"]).version == 4


async def test_unique_request_ids(
    client: AsyncClient,
    valid_payload: dict[str, object],
) -> None:
    first = await client.post("/api/v1/messages", json=valid_payload)
    second = await client.post("/api/v1/messages", json=valid_payload)

    assert first.headers["X-Request-ID"] != second.headers["X-Request-ID"]


async def test_message_logging(
    client: AsyncClient,
    valid_payload: dict[str, object],
    capsys: pytest.CaptureFixture[str],
) -> None:
    response = await client.post(
        "/api/v1/messages",
        json=valid_payload,
    )

    output = capsys.readouterr().out

    events = [json.loads(line) for line in output.splitlines() if line.strip()]

    event = next(item for item in events if item["event"] == "message.ingested")

    assert event["channel"] == "web"
    assert event["status"] == "received"
    assert event["request_id"] == response.headers["X-Request-ID"]


async def test_sensitive_content_excluded_from_logs(
    client: AsyncClient,
    valid_payload: dict[str, object],
    capsys: pytest.CaptureFixture[str],
) -> None:
    valid_payload["text"] = "My password is SECRET_PASSWORD_123"

    await client.post("/api/v1/messages", json=valid_payload)

    output = capsys.readouterr().out

    assert "message.ingested" in output
    assert "SECRET_PASSWORD_123" not in output
    assert "sender_001" not in output

from httpx import ASGITransport, AsyncClient

from guest_chat.config import Settings
from guest_chat.main import create_app


async def test_health_endpoint() -> None:
    settings = Settings(
        profile="test",
        allow_cloud=False,
    )

    app = create_app(settings=settings)

    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:
        response = await client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

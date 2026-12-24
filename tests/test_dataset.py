from pathlib import Path

import pytest
from evals.schemas import EvaluationCase
from httpx import ASGITransport, AsyncClient

from guest_chat.config import Settings
from guest_chat.main import create_app

DATASET_PATH = (
    Path(__file__).resolve().parents[1] / "evals" / "datasets" / "guest_messages_v1.jsonl"
)


def load_dataset() -> list[EvaluationCase]:
    """Load and validate synthetic evaluation cases."""

    with DATASET_PATH.open(encoding="utf-8") as file:
        return [EvaluationCase.model_validate_json(line) for line in file if line.strip()]


CASES = load_dataset()


def test_dataset_not_empty() -> None:
    assert len(CASES) >= 12


def test_unique_case_ids() -> None:
    ids = [case.case_id for case in CASES]

    assert len(ids) == len(set(ids))


def test_unique_message_ids() -> None:
    ids = [case.payload.message_id for case in CASES]

    assert len(ids) == len(set(ids))


def test_language_coverage() -> None:
    languages = {case.language for case in CASES}

    assert {"en", "it", "fr", "es", "de"} <= languages


@pytest.mark.parametrize(
    "case",
    CASES,
    ids=[case.case_id for case in CASES],
)
async def test_dataset_message_ingestion(
    case: EvaluationCase,
) -> None:
    app = create_app(
        settings=Settings(
            profile="test",
            allow_cloud=False,
        )
    )

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as client:
        response = await client.post(
            "/api/v1/messages",
            json=case.payload.model_dump(mode="json"),
        )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "received"
    assert data["external_message_id"] == case.payload.message_id


@pytest.mark.integration
async def test_dataset_replay() -> None:
    """Verify ingestion and deduplication across the entire dataset."""

    app = create_app(
        settings=Settings(
            profile="test",
            allow_cloud=False,
        )
    )

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as client:
        for case in CASES:
            response = await client.post(
                "/api/v1/messages",
                json=case.payload.model_dump(mode="json"),
            )

            assert response.status_code == 200
            assert response.json()["status"] == "received"

        for case in CASES:
            response = await client.post(
                "/api/v1/messages",
                json=case.payload.model_dump(mode="json"),
            )

            assert response.status_code == 200
            assert response.json()["status"] == "duplicate"

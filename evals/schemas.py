from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from guest_chat.domain.enums import GuestStage
from guest_chat.infrastructure.channels.web import WebMessagePayload


class ExpectedOutcome(BaseModel):
    """Expected behaviour for an evaluation scenario."""

    model_config = ConfigDict(extra="forbid")

    intents: list[str] = Field(min_length=1)
    actions: list[str] = Field(min_length=1)


class EvaluationCase(BaseModel):
    """Synthetic guest message evaluation case."""

    model_config = ConfigDict(extra="forbid")

    case_id: str = Field(pattern=r"^case_\d{3,}$")
    language: Literal["en", "it", "fr", "es", "de"]
    guest_stage: GuestStage
    payload: WebMessagePayload
    expected: ExpectedOutcome

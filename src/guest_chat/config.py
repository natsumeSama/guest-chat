from typing import Literal, Self

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application configuration loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_prefix="GUEST_CHAT_",
        env_file=".env",
        env_file_encoding="utf-8",
        frozen=True,
    )

    profile: Literal["test", "local", "cloud"] = "local"
    allow_cloud: bool = False

    @model_validator(mode="after")
    def validate_cloud_access(self) -> Self:
        if self.profile == "cloud" and not self.allow_cloud:
            raise ValueError("Cloud profile requires GUEST_CHAT_ALLOW_CLOUD=true")

        if self.profile != "cloud" and self.allow_cloud:
            raise ValueError("Cloud access requires GUEST_CHAT_PROFILE=cloud")

        return self

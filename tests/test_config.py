import os
from pathlib import Path

import pytest
from pydantic import ValidationError

from guest_chat.config import Settings


@pytest.fixture(autouse=True)
def isolate_settings(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    monkeypatch.chdir(tmp_path)

    for key in list(os.environ):
        if key.upper().startswith("GUEST_CHAT_"):
            monkeypatch.delenv(key)


def test_defaults() -> None:
    settings = Settings()

    assert settings.profile == "local"
    assert settings.allow_cloud is False


def test_environment_overrides_file(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    Path(".env").write_text(
        "GUEST_CHAT_PROFILE=test\n",
        encoding="utf-8",
    )

    assert Settings().profile == "test"

    monkeypatch.setenv("GUEST_CHAT_PROFILE", "local")

    assert Settings().profile == "local"


@pytest.mark.parametrize("profile", ["unknown", "cloud"])
def test_invalid_or_unapproved_profile(
    profile: str,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("GUEST_CHAT_PROFILE", profile)

    with pytest.raises(ValidationError):
        Settings()


@pytest.mark.parametrize("profile", ["test", "local"])
def test_offline_profiles_reject_cloud(
    profile: str,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("GUEST_CHAT_PROFILE", profile)
    monkeypatch.setenv("GUEST_CHAT_ALLOW_CLOUD", "true")

    with pytest.raises(ValidationError):
        Settings()


def test_explicit_cloud_opt_in(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("GUEST_CHAT_PROFILE", "cloud")
    monkeypatch.setenv("GUEST_CHAT_ALLOW_CLOUD", "true")

    assert Settings().allow_cloud is True

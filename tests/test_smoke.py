import guest_chat


def test_package_import() -> None:
    assert guest_chat.__name__ == "guest_chat"

from app import hash_password, verify_password


def test_the_right_password_is_accepted() -> None:
    assert verify_password("correct horse", hash_password("correct horse")) is True


def test_a_wrong_password_is_refused() -> None:
    assert verify_password("wrong", hash_password("correct horse")) is False


def test_the_stored_value_is_text_without_the_password() -> None:
    stored = hash_password("correct horse")
    assert isinstance(stored, str)
    assert "correct horse" not in stored

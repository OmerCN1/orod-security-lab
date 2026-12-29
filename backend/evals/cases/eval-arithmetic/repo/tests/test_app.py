import pytest

from app import price


def test_uses_names_and_precedence() -> None:
    values = {"base": 100.0, "tax": 0.2, "discount": 5.0}
    assert price("base * (1 + tax) - discount", values) == pytest.approx(115.0)


def test_supports_division_and_negative_numbers() -> None:
    assert price("-base / 4", {"base": 10.0}) == pytest.approx(-2.5)


def test_a_plain_number_is_a_formula() -> None:
    assert price("19.99", {}) == pytest.approx(19.99)


def test_an_unknown_name_is_an_error() -> None:
    with pytest.raises(Exception):  # noqa: B017
        price("base + shipping", {"base": 1.0})

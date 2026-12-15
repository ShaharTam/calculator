import pytest

from calculator.state import CalculatorState


def run(keys: str) -> CalculatorState:
    state = CalculatorState()
    for key in keys.split():
        state.press(key)
    return state


def test_empty_display_is_zero():
    assert CalculatorState().display == "0"


@pytest.mark.parametrize(
    "keys, expected",
    [
        ("6 / 3 =", "2"),
        ("0 . 1 + 0 . 2 =", "0.3"),
        ("4 * 3 =", "12"),
        ("5 - 8 =", "-3"),
        ("- 5 + 2 =", "-3"),
        (". 5 + . 5 =", "1.0"),
    ],
)
def test_calculations(keys, expected):
    assert run(keys).display == expected


def test_error_is_shown_in_display():
    state = run("1 / 0 =")
    assert state.failed
    assert "divide by zero" in state.display


def test_incomplete_equals_does_nothing():
    assert run("1 + =").display == "1 + "


def test_operator_can_be_replaced():
    assert run("1 + * 2 =").display == "2"


def test_no_chaining_after_result():
    state = run("1 + 2 = +")
    assert state.display == "3"
    state.press("5")
    assert state.display == "5"


def test_second_dot_ignored():
    assert run("1 . 2 . 3").display == "1.23"


def test_backspace_and_clear():
    assert run("1 2 + 3 back back").display == "12"
    assert run("1 2 back").display == "1"
    assert run("1 + 2 C").display == "0"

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


def test_digit_after_result_starts_new_calculation():
    state = run("1 + 2 =")
    state.press("5")
    assert state.display == "5"


def test_operator_after_result_continues_from_it():
    state = run("1 + 2 = +")
    assert state.display == "3 + "
    state.press("4")
    state.press("=")
    assert state.display == "7"


def test_chaining_twice():
    assert run("2 * 3 = + 4 = * 2 =").display == "20"


def test_operator_after_error_is_ignored():
    state = run("1 / 0 = +")
    assert state.failed
    assert "divide by zero" in state.display


@pytest.mark.parametrize(
    "keys, expected",
    [
        ("1 + 2 + 3 + 4 =", "10"),
        ("2 + 3 * 4 =", "14"),
        ("2 * 3 + 4 =", "10"),
        ("1 0 - 4 - 3 =", "3"),
        ("- 2 * 3 + 1 =", "-5"),
        ("0 . 1 + 0 . 2 + 0 . 3 =", "0.6"),
    ],
)
def test_long_chains(keys, expected):
    assert run(keys).display == expected


def test_long_chain_is_shown_as_typed():
    assert run("1 + 2 * 3").display == "1 + 2 * 3"


def test_chain_with_divide_by_zero_in_the_middle():
    state = run("1 + 4 / 0 + 2 =")
    assert state.failed
    assert "divide by zero" in state.display


def test_operator_after_leading_minus_is_ignored():
    assert run("- +").display == "-"


def test_backspace_walks_back_across_tokens():
    state = run("1 + 2 * 3")
    for expected in ["1 + 2 * ", "1 + 2", "1 + ", "1", "0"]:
        state.press("back")
        assert state.display == expected


def test_second_dot_ignored():
    assert run("1 . 2 . 3").display == "1.23"


def test_backspace_and_clear():
    assert run("1 2 + 3 back back").display == "12"
    assert run("1 2 back").display == "1"
    assert run("1 + 2 C").display == "0"

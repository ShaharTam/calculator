from decimal import Decimal

import pytest

from calculator import (
    OPERATIONS,
    InvalidExpressionError,
    InvalidNumberError,
    InvalidOperatorError,
    add,
    calculate,
    divide,
    evaluate,
    multiply,
    subtract,
    to_decimal,
)


@pytest.mark.parametrize(
    "a, b, expected",
    [
        ("2", "3", "5"),
        ("-2", "-3", "-5"),
        ("-2", "3", "1"),
        ("0", "0", "0"),
        ("0.1", "0.2", "0.3"),
        ("1.5", "2.25", "3.75"),
    ],
)
def test_add(a, b, expected):
    assert add(a, b) == Decimal(expected)


@pytest.mark.parametrize(
    "a, b, expected",
    [
        ("5", "3", "2"),
        ("3", "5", "-2"),
        ("-2", "-3", "1"),
        ("0", "0", "0"),
        ("0.3", "0.1", "0.2"),
    ],
)
def test_subtract(a, b, expected):
    assert subtract(a, b) == Decimal(expected)


@pytest.mark.parametrize(
    "a, b, expected",
    [
        ("4", "3", "12"),
        ("-4", "3", "-12"),
        ("-4", "-3", "12"),
        ("5", "0", "0"),
        ("0.1", "3", "0.3"),
        ("1.5", "1.5", "2.25"),
    ],
)
def test_multiply(a, b, expected):
    assert multiply(a, b) == Decimal(expected)


@pytest.mark.parametrize(
    "a, b, expected",
    [
        ("6", "3", "2"),
        ("-6", "3", "-2"),
        ("-6", "-3", "2"),
        ("0", "5", "0"),
        ("1", "4", "0.25"),
        ("0.3", "0.1", "3"),
    ],
)
def test_divide(a, b, expected):
    assert divide(a, b) == Decimal(expected)


@pytest.mark.parametrize("divisor", ["0", "0.0", "-0"])
def test_divide_by_zero(divisor):
    with pytest.raises(ZeroDivisionError, match="divide by zero"):
        divide("1", divisor)


def test_zero_divided_by_zero():
    with pytest.raises(ZeroDivisionError):
        divide("0", "0")


@pytest.mark.parametrize(
    "a, operator, b, expected",
    [
        ("2", "+", "3", "5"),
        ("5", "-", "3", "2"),
        ("4", "*", "3", "12"),
        ("6", "/", "3", "2"),
        ("0.1", "+", "0.2", "0.3"),
    ],
)
def test_calculate_dispatches_each_operator(a, operator, b, expected):
    assert calculate(a, operator, b) == Decimal(expected)


def test_calculate_accepts_numbers_and_strings():
    assert calculate(2, "+", 3) == Decimal("5")
    assert calculate(0.1, "+", 0.2) == Decimal("0.3")
    assert calculate(Decimal("1.5"), "*", "2") == Decimal("3.0")


@pytest.mark.parametrize("operator", ["%", "x", "", "**", "plus", None])
def test_calculate_rejects_unknown_operator(operator):
    with pytest.raises(InvalidOperatorError):
        calculate("1", operator, "2")


def test_calculate_divide_by_zero():
    with pytest.raises(ZeroDivisionError):
        calculate("1", "/", "0")


def test_operations_mapping_lists_the_four_operators():
    assert list(OPERATIONS) == ["+", "-", "*", "/"]


@pytest.mark.parametrize("value", ["abc", "", "1,5", "1.2.3", "NaN", "Infinity", "-inf", None, True, [1]])
def test_to_decimal_rejects_bad_values(value):
    with pytest.raises(InvalidNumberError):
        to_decimal(value)


def test_to_decimal_strips_whitespace():
    assert to_decimal("  2.5 ") == Decimal("2.5")


def test_to_decimal_keeps_float_as_written():
    assert to_decimal(0.1) == Decimal("0.1")


def test_invalid_number_is_reported_through_calculate():
    with pytest.raises(InvalidNumberError):
        calculate("abc", "+", "1")


def test_errors_are_value_errors():
    assert issubclass(InvalidOperatorError, ValueError)
    assert issubclass(InvalidNumberError, ValueError)


@pytest.mark.parametrize(
    "tokens, expected",
    [
        (["7"], "7"),
        (["2", "+", "3"], "5"),
        (["1", "+", "2", "+", "3", "+", "4"], "10"),
        (["2", "+", "3", "*", "4"], "14"),
        (["2", "*", "3", "+", "4"], "10"),
        (["10", "-", "4", "-", "3"], "3"),
        (["100", "/", "10", "/", "5"], "2"),
        (["2", "+", "6", "/", "3", "*", "2", "-", "1"], "5"),
        (["0.1", "+", "0.2", "+", "0.3"], "0.6"),
        ([2, "+", Decimal("3"), "*", "4"], "14"),
    ],
)
def test_evaluate(tokens, expected):
    assert evaluate(tokens) == Decimal(expected)


def test_evaluate_does_not_change_its_input():
    tokens = ["2", "+", "3", "*", "4"]
    evaluate(tokens)
    assert tokens == ["2", "+", "3", "*", "4"]


@pytest.mark.parametrize("tokens", [[], ["1", "+"], ["1", "+", "2", "*"]])
def test_evaluate_rejects_wrong_shape(tokens):
    with pytest.raises(InvalidExpressionError):
        evaluate(tokens)


def test_evaluate_rejects_unknown_operator():
    with pytest.raises(InvalidOperatorError):
        evaluate(["1", "+", "2", "%", "3"])


def test_evaluate_rejects_bad_number():
    with pytest.raises(InvalidNumberError):
        evaluate(["1", "+", "x", "+", "3"])
    with pytest.raises(InvalidNumberError):
        evaluate(["1", "+", "2", "*", "+"])


def test_evaluate_divide_by_zero_in_the_middle():
    with pytest.raises(ZeroDivisionError):
        evaluate(["1", "+", "4", "/", "0", "+", "2"])

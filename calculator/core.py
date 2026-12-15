"""Calculator core: four operations on Decimal numbers.

This module never prints, reads input or exits. It takes values and returns
a Decimal or raises, so a CLI or a web layer can wrap it.
"""

from decimal import Decimal, InvalidOperation
from typing import Callable, Union

Number = Union[Decimal, int, float, str]


class CalculatorError(Exception):
    """Base class for errors raised by the calculator."""


class InvalidOperatorError(CalculatorError, ValueError):
    """The operator is not one of + - * /."""


class InvalidNumberError(CalculatorError, ValueError):
    """The value cannot be read as a finite number."""


def to_decimal(value: Number) -> Decimal:
    """Convert a value to a finite Decimal.

    Strings are parsed exactly as written. Floats go through repr() so that
    0.1 becomes Decimal("0.1") and not the long binary approximation.
    """
    if isinstance(value, bool):
        raise InvalidNumberError(f"Not a number: {value!r}")
    try:
        if isinstance(value, Decimal):
            result = value
        elif isinstance(value, float):
            result = Decimal(repr(value))
        elif isinstance(value, (int, str)):
            result = Decimal(value.strip() if isinstance(value, str) else value)
        else:
            raise InvalidNumberError(f"Not a number: {value!r}")
    except InvalidOperation:
        raise InvalidNumberError(f"Not a number: {value!r}") from None
    if not result.is_finite():
        raise InvalidNumberError(f"Not a finite number: {value!r}")
    return result


def add(a: Number, b: Number) -> Decimal:
    return to_decimal(a) + to_decimal(b)


def subtract(a: Number, b: Number) -> Decimal:
    return to_decimal(a) - to_decimal(b)


def multiply(a: Number, b: Number) -> Decimal:
    return to_decimal(a) * to_decimal(b)


def divide(a: Number, b: Number) -> Decimal:
    divisor = to_decimal(b)
    if divisor == 0:
        raise ZeroDivisionError("Cannot divide by zero")
    return to_decimal(a) / divisor


# One public mapping, so the CLI and a UI share the same operator list.
OPERATIONS: dict[str, Callable[[Number, Number], Decimal]] = {
    "+": add,
    "-": subtract,
    "*": multiply,
    "/": divide,
}


def calculate(a: Number, operator: str, b: Number) -> Decimal:
    """Apply `operator` to `a` and `b` and return the result."""
    try:
        operation = OPERATIONS[operator]
    except (KeyError, TypeError):
        valid = " ".join(OPERATIONS)
        raise InvalidOperatorError(
            f"Unknown operator {operator!r}; use one of: {valid}"
        ) from None
    return operation(a, b)

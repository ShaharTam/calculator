"""Key-press logic for the calculator UI, with no GUI code.

An expression is a chain `n op n op n ...`, kept as a list of strings that
alternate number, operator. `*` and `/` bind tighter than `+` and `-`.
After `=` the result is shown. An operator then continues from the result;
a digit starts a new calculation.
"""

from typing import List

from .core import OPERATIONS, CalculatorError, evaluate


class CalculatorState:
    def __init__(self) -> None:
        self.clear()

    def clear(self) -> None:
        self.tokens: List[str] = []  # number, operator, number, ...
        self.result = ""  # shown after "=", result or error text
        self.failed = False

    @property
    def display(self) -> str:
        if self.result:
            return self.result
        parts = []
        for index, token in enumerate(self.tokens):
            parts.append(f" {token} " if index % 2 else token)
        return "".join(parts) or "0"

    def press(self, key: str) -> None:
        """Handle one key: a digit, '.', an operator, '=', 'C' or 'back'."""
        if key == "C":
            self.clear()
        elif key == "back":
            self._backspace()
        elif key == "=":
            self._equals()
        elif key in OPERATIONS:
            self._operator(key)
        elif key == "." or (len(key) == 1 and key.isdigit()):
            self._digit(key)

    def _ends_with_operator(self) -> bool:
        # Slots alternate number, operator, so "-" can be either: go by position.
        return len(self.tokens) % 2 == 0 and bool(self.tokens)

    def _digit(self, key: str) -> None:
        if self.result:
            self.clear()
        if not self.tokens or self._ends_with_operator():
            self.tokens.append("0." if key == "." else key)
            return
        text = self.tokens[-1]
        if key == "." and "." in text:
            return
        self.tokens[-1] = text + key

    def _operator(self, key: str) -> None:
        if self.result:
            if self.failed:
                return  # an error cannot be continued
            self.tokens = [self.result]
            self.result = ""
        if not self.tokens:
            if key == "-":
                self.tokens = ["-"]  # leading minus sign
        elif self._ends_with_operator():
            self.tokens[-1] = key  # replace the operator
        elif self.tokens[-1] != "-":  # a lone "-" is only a sign, not a number
            self.tokens.append(key)

    def _backspace(self) -> None:
        if self.result:
            self.clear()
        elif self.tokens:
            if self._ends_with_operator():
                self.tokens.pop()
            else:
                self.tokens[-1] = self.tokens[-1][:-1]
                if not self.tokens[-1]:
                    self.tokens.pop()

    def _equals(self) -> None:
        if self.result or len(self.tokens) < 3 or self._ends_with_operator():
            return
        try:
            self.result = str(evaluate(self.tokens))
            self.failed = False
        except (CalculatorError, ZeroDivisionError) as error:
            self.result = f"Error: {error}"
            self.failed = True

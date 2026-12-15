"""Key-press logic for the calculator UI, with no GUI code.

One calculation is `a operator b`. Results are not chained: after `=` the
result is only shown, and the next digit starts a new calculation.
"""

from .core import OPERATIONS, CalculatorError, calculate


class CalculatorState:
    def __init__(self) -> None:
        self.clear()

    def clear(self) -> None:
        self.a = ""
        self.operator = ""
        self.b = ""
        self.result = ""  # shown after "=", result or error text
        self.failed = False

    @property
    def display(self) -> str:
        if self.result:
            return self.result
        return f"{self.a}{self.operator and ' ' + self.operator + ' '}{self.b}" or "0"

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

    def _digit(self, key: str) -> None:
        if self.result:
            self.clear()
        target = "b" if self.operator else "a"
        text = getattr(self, target)
        if key == "." and "." in text:
            return
        if key == "." and not text:
            key = "0."
        setattr(self, target, text + key)

    def _operator(self, key: str) -> None:
        if self.result:
            return  # no chaining: start a new calculation with a digit
        if self.operator and not self.b:
            self.operator = key  # replace the operator
        elif not self.operator and self.a:
            self.operator = key
        elif not self.a and key == "-":
            self.a = "-"  # leading minus sign

    def _backspace(self) -> None:
        if self.result:
            self.clear()
        elif self.b:
            self.b = self.b[:-1]
        elif self.operator:
            self.operator = ""
        else:
            self.a = self.a[:-1]

    def _equals(self) -> None:
        if self.result or not (self.a and self.operator and self.b):
            return
        try:
            self.result = str(calculate(self.a, self.operator, self.b))
            self.failed = False
        except (CalculatorError, ZeroDivisionError) as error:
            self.result = f"Error: {error}"
            self.failed = True

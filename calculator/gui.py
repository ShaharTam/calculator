"""Tkinter window for the calculator. All logic lives in CalculatorState."""

import tkinter as tk
from tkinter import ttk

from .core import OPERATIONS
from .state import CalculatorState

_DIGIT_ROWS = [["7", "8", "9"], ["4", "5", "6"], ["1", "2", "3"], ["0", ".", "="]]


class CalculatorWindow:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.state = CalculatorState()
        root.title("Calculator")
        root.resizable(False, False)

        self.text = tk.StringVar()
        self.display = ttk.Label(
            root, textvariable=self.text, anchor="e", font=("Segoe UI", 20),
            width=22, padding=8, relief="sunken",
        )
        self.display.grid(row=0, column=0, columnspan=4, padx=6, pady=6, sticky="ew")

        for r, row in enumerate(_DIGIT_ROWS, start=1):
            for c, key in enumerate(row):
                self._button(key, r, c)
        for r, op in enumerate(OPERATIONS, start=1):  # keys follow the core
            self._button(op, r, 3)
        self._button("C", 5, 0)
        self._button("back", 5, 1, columnspan=3, label="Backspace")

        root.bind("<Key>", self._on_key)
        self._refresh()

    def _button(self, key, row, col, columnspan=1, label=None) -> None:
        ttk.Button(
            self.root, text=label or key, width=6 if columnspan == 1 else 20,
            command=lambda: self._press(key),
        ).grid(row=row, column=col, columnspan=columnspan, padx=3, pady=3, ipady=6)

    def _on_key(self, event: tk.Event) -> None:
        if event.keysym in ("Return", "KP_Enter"):
            self._press("=")
        elif event.keysym == "BackSpace":
            self._press("back")
        elif event.keysym == "Escape":
            self._press("C")
        elif event.char:
            self._press(event.char)

    def _press(self, key: str) -> None:
        self.state.press(key)
        self._refresh()

    def _refresh(self) -> None:
        self.text.set(self.state.display)
        self.display.configure(foreground="red" if self.state.failed else "")


def main() -> int:
    root = tk.Tk()
    CalculatorWindow(root)
    root.mainloop()
    return 0

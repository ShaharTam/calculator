# calculator

A small Python calculator with four operations: addition, subtraction,
multiplication and division. Numbers are `decimal.Decimal`, so `0.1 + 0.2`
is exactly `0.3`.

## Command line

```
python -m calculator 6 / 3      # 2
python -m calculator 0.1 + 0.2  # 0.3
python -m calculator 4 "*" 3    # 12
```

Quote `*` if your shell expands it. Errors go to stderr with exit code 1.

## Window

```
python -m calculator --gui
```

A tkinter window (standard library, nothing to install). Use the buttons or
the keyboard: digits, `+ - * /`, Enter for `=`, Backspace, Esc to clear.
Results are not chained: after `=`, type a digit to start a new calculation.

## Use as a library

```python
from calculator import calculate

calculate("0.1", "+", "0.2")  # Decimal('0.3')
```

Pass numbers as strings (or ints). The core never prints or exits. It returns
a `Decimal` or raises `InvalidOperatorError`, `InvalidNumberError` or
`ZeroDivisionError`.

## Tests

```
pip install pytest
python -m pytest
```

## Layout

- `calculator/core.py`: the four operations, `calculate`, and the errors
- `calculator/cli.py`: command line wrapper
- `calculator/state.py`: key-press logic for the window, no GUI code
- `calculator/gui.py`: tkinter window
- `tests/`: pytest tests

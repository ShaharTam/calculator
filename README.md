# calculator

A small Python calculator with four operations: addition, subtraction,
multiplication and division, on two or more numbers. `*` and `/` are done
before `+` and `-`, so `2 + 3 * 4` is 14. There are no parentheses. Numbers
are `decimal.Decimal`, so `0.1 + 0.2` is exactly `0.3`.

## Command line

```
python -m calculator 6 / 3      # 2
python -m calculator 0.1 + 0.2  # 0.3
python -m calculator 4 "*" 3    # 12
python -m calculator 2 + 3 "*" 4   # 14
python -m calculator 1 + 2 + 3 + 4 # 10
```

Quote `*` if your shell expands it. Errors (bad number, bad operator, division
by zero, a dangling operator) go to stderr with exit code 1.

## Window

```
python -m calculator --gui
```

A tkinter window (standard library, nothing to install). Use the buttons or
the keyboard: digits, `+ - * /`, Enter for `=`, Backspace, Esc to clear.
A leading `-` makes a negative first number. Pressing a second operator
replaces the first. After `=`, press an operator to continue from the result,
or a digit to start a new calculation. An error result cannot be continued.

## Use as a library

```python
from calculator import calculate, evaluate

calculate("0.1", "+", "0.2")  # Decimal('0.3')
evaluate(["2", "+", "3", "*", "4"])  # Decimal('14')
```

Pass numbers as strings (or ints). The core never prints or exits. It returns
a `Decimal` or raises `InvalidOperatorError`, `InvalidNumberError`,
`InvalidExpressionError` or `ZeroDivisionError`.

## Tests

```
pip install pytest
python -m pytest
```

There are 143 tests: core, CLI, key-press state, and the tkinter window
(`tests/test_gui.py`, which builds the real window, skips itself if no display
is available, and checks the buttons and key bindings).

## Layout

- `calculator/core.py`: the four operations, `calculate`, `evaluate` (chains), and the errors
- `calculator/cli.py`: command line wrapper
- `calculator/state.py`: key-press logic for the window, no GUI code
- `calculator/gui.py`: tkinter window
- `calculator/__main__.py`: entry point for `python -m calculator`
- `tests/`: pytest tests (`test_core`, `test_cli`, `test_state`, `test_gui`)

## How AI was used

This app was built with [Claude Code](https://claude.com/claude-code), an AI
coding assistant that works in the terminal, with a human making the
decisions. Claude wrote the code, tests and docs, and I directed it and
reviewed the results. The project took several work sessions.

**Workflow**

1. **Plan first.** For each stage I gave a one-line goal ("create a calculator
   app, with only 4 basic actions... tests as well... in Python", later "add
   ui to this app"). Claude wrote a plan file and made no changes until I said
   "Start the plan".
2. **I settled the open questions.** I answered the plan's questions line by
   line. The decisions below were mine, not the AI's:
   - Python with pytest.
   - `decimal.Decimal` instead of `float`, so `0.1 + 0.2` is exactly `0.3`.
   - A core with no I/O, so any UI can reuse it.
   - A tkinter desktop window, not a web UI. I first said "web" and changed it
     to "desktop" when I answered the plan's open question.
   - No chaining of results after `=` at first. It was added later: an
  operator after `=` now continues from the result.
   - Never push straight to `main`: use a branch and a pull request.
3. **Claude built it.** It wrote `core.py`, `cli.py`, `state.py`, `gui.py`, the
   tests and this README, and ran the test suite itself.
4. **I reviewed and shipped.** Commits, branches and pull requests happened
   only when I asked for them.

**What the AI did and didn't verify**

- The test suite was run (65 tests for the core and CLI, 79 after the window
  was added, 143 now). Python and pytest were installed on the machine only after Claude
  asked and I agreed.
- The tkinter window was launched and stayed open, but the AI never saw it.
  `tests/test_gui.py` drives the widgets programmatically and does not check
  how the window looks, so check that by hand.
- Claude pushed the first placeholder README straight to `main`. That
  happened before I set the branch-and-PR rule, and it has followed the rule
  since.

**Questions I asked along the way**

I also used it as a tutor, for example to explain how `Decimal` and `float`
differ and how to run the finished tool. The answers shaped the Decimal
choice above.

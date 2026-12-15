# calculator

A small Python calculator with four operations: addition, subtraction,
multiplication and division, on two or more numbers. `*` and `/` are done
before `+` and `-`, so `2 + 3 * 4` is 14. There are no parentheses. Numbers
are `decimal.Decimal`, so `0.1 + 0.2` is exactly `0.3`.

## Command line

```
python -m calculator 6 / 3          # 2
python -m calculator 0.1 + 0.2      # 0.3
python -m calculator 4 "*" 3        # 12
python -m calculator 2 + 3 "*" 4    # 14
python -m calculator 1 + 2 + 3 + 4  # 10
```

Quote `*` if your shell expands it. Exit codes:

- `0`: success.
- `1`: a calculation error (bad number, bad operator, division by zero),
  printed to stderr.
- `2`: a malformed chain, such as `1 +` or `1 + 2 +`. It must be a number,
  then operator and number pairs. argparse prints a usage message to stderr.

## Window

```
python -m calculator --gui
```

A tkinter window (standard library, nothing to install). Use the buttons or
the keyboard: digits, `+ - * /`, Enter for `=`, Backspace, Esc to clear.
A leading `-` makes a negative first number. Pressing a second operator
replaces the first. After `=`, press an operator to continue from the result,
or a digit to start a new calculation. An error result cannot be continued.

The display is 22 characters wide. A chain longer than that as shown
(operators have spaces around them, so `1+2*3+4*5+6*7+8*9` is 33 characters)
overflows and can be cut off. The result is still correct.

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

There are 143 tests: core, CLI, key-press state, and the tkinter window.

The 24 tests in `tests/test_gui.py` build the real window, click its buttons
and send key presses in code. They are skipped if tkinter is missing or there
is no display. One test warns, rather than fails, when a long chain is wider
than the display; that is the pytest warning you see in a normal run.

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
reviewed the results. The project took four work sessions.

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
   - No chaining of results after `=` at first. That was later reversed:
     an operator after `=` now continues from the result.
   - Never push straight to `main`: use a branch and a pull request.
3. **Claude built it.** It wrote `core.py`, `cli.py`, `state.py`, `gui.py`, the
   tests and this README, and ran the test suite itself. Later stages added
   chains of more than two numbers (`2 + 3 * 4`), then the tkinter window
   tests, then this README update, each on its own branch and pull request.
4. **I reviewed and shipped.** Commits, branches and pull requests happened
   only when I asked for them.

**What the AI did and didn't verify**

- The test suite was run (65 tests for the core and CLI, 79 after the window
  was added, 143 now). Python and pytest were installed on the machine only after
  Claude asked and I agreed.
- The tkinter window's buttons and keys were clicked and pressed by script,
  and `tests/test_gui.py` is no longer just a smoke test. But nobody has
  looked at the window on screen, so check how it looks by hand.
- Claude's first draft of the README update was wrong in places. It said a
  malformed chain such as `1 +` exits with code 1 (it exits with 2), and it
  left out the display width and the GUI-test details. I caught these on
  review, and Claude checked them by running the CLI and the tests before
  fixing them.
- Claude pushed the first placeholder README straight to `main`. That
  happened before I set the branch-and-PR rule, and it has followed the rule
  since.

**Questions I asked along the way**

I also used it as a tutor, for example to explain how `Decimal` and `float`
differ and how to run the finished tool. The answers shaped the Decimal
choice above.

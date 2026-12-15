"""Command line wrapper around the calculator core."""

import argparse
import sys
from typing import Optional, Sequence

from .core import CalculatorError, evaluate


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="calculator",
        description=(
            "Add, subtract, multiply or divide a chain of numbers. "
            "* and / are done before + and -."
        ),
        epilog='Quote the operator if your shell expands it, e.g. 2 + 3 "*" 4.',
    )
    parser.epilog += " Run with --gui alone for a window."
    parser.add_argument(
        "expression",
        nargs="+",
        help="numbers and operators in turn, e.g. 2 + 3 '*' 4 (operators: + - * /)",
    )
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    args_list = sys.argv[1:] if argv is None else list(argv)
    if args_list == ["--gui"]:
        from .gui import main as gui_main  # tkinter only loaded when asked

        return gui_main()
    parser = build_parser()
    args = parser.parse_args(args_list)
    if len(args.expression) < 3 or len(args.expression) % 2 == 0:
        parser.error("expected a number, then operator and number pairs")
    try:
        result = evaluate(args.expression)
    except (CalculatorError, ZeroDivisionError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    print(result)
    return 0

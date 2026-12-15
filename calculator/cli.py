"""Command line wrapper around the calculator core."""

import argparse
import sys
from typing import Optional, Sequence

from .core import CalculatorError, calculate


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="calculator",
        description="Add, subtract, multiply or divide two numbers.",
        epilog='Quote the operator if your shell expands it, e.g. 6 "*" 3.',
    )
    parser.add_argument("a", help="first number")
    parser.add_argument("operator", help="one of + - * /")
    parser.add_argument("b", help="second number")
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        result = calculate(args.a, args.operator, args.b)
    except (CalculatorError, ZeroDivisionError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    print(result)
    return 0

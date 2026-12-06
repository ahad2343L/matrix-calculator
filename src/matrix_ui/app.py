"""Main loop and entry point."""
from __future__ import annotations

import argparse
from typing import Sequence

from matrixlab import MatrixError
from rich.console import Console
from rich.text import Text

from .dashboard import render_dashboard
from .display import Labelled, result_panel, show_error
from .matrix_input import enter_matrix
from .menus import OPERATIONS, Operation, choose
from .prompts import Cancelled, ask_number, pause
from .styles import DEFAULT_PRECISION, THEME

# User-caused failures: show a message and stay in the app. Anything else is a bug.
USER_ERRORS = (MatrixError, TypeError)


def _collect(console: Console, op: Operation, precision: int):
    a = enter_matrix(console, "A", precision)
    inputs: list[Labelled] = [("Matrix A", a)]
    args: list = [a]
    if op.arity == "binary":
        b = enter_matrix(console, "B", precision)
        inputs.append(("Matrix B", b))
        args.append(b)
    elif op.arity == "scalar":
        k = ask_number(console, "Scalar k")
        inputs.append(("Scalar k", k))
        args.append(k)
    return inputs, args


def run_operation(console: Console, op: Operation, precision: int) -> None:
    console.print(Text("Type q at any prompt to cancel.", style="muted"))
    try:
        inputs, args = _collect(console, op, precision)
        result = op.run(*args)
    except Cancelled:
        console.print(Text("Cancelled.", style="muted"))
        pause(console)
        return
    except USER_ERRORS as exc:
        show_error(console, str(exc))
        pause(console)
        return
    console.print()
    console.print(result_panel(op.title, inputs, result, precision))
    pause(console)


def operations_menu(console: Console, precision: int) -> None:
    labels = [op.title for op in OPERATIONS]
    while True:
        console.clear()
        choice = choose(console, "Matrix Operations", labels)
        if choice == 0:
            return
        run_operation(console, OPERATIONS[choice - 1], precision)


def run(console: Console, precision: int) -> int:
    while True:
        console.clear()
        console.print(render_dashboard())
        choice = choose(console, "Main Menu", ["Matrix Operations"], "Exit")
        if choice == 0:
            console.print(Text("Goodbye.", style="muted"))
            return 0
        operations_menu(console, precision)


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="matrix-ui", description="Matrix Calculator")
    ap.add_argument("--precision", type=int, default=DEFAULT_PRECISION,
                    help="significant digits for floats (default: %(default)s)")
    args = ap.parse_args(argv)
    if not 1 <= args.precision <= 17:
        ap.error("--precision must be between 1 and 17")
    return run(Console(theme=THEME), args.precision)
"""Input loop and glue. The only module that touches stdin/stdout."""
from __future__ import annotations

import argparse
from typing import Sequence

from rich.console import Console
from rich.text import Text

from matrixlab import MatrixError

from .parser import ParseError, parse
from .render import (
    DEFAULT_PRECISION, render_error, render_help, render_value, render_vars,
)
from .session import EvalError, Outcome, Session

try:  # line editing + history on Unix; harmless to skip elsewhere
    import readline  # noqa: F401
except ImportError:
    pass

# User-caused errors: show one line, keep the session alive. TypeError appears when
# Matrix() rejects a literal's dtype (e.g. an int too large for int64). Anything
# else is a bug and should surface as a traceback.
_USER_ERRORS = (ParseError, EvalError, MatrixError, TypeError)

BANNER = "matrix — type 'help' for syntax, 'quit' to leave"


def _show(console: Console, session: Session, outcome: Outcome, precision: int) -> None:
    match outcome.kind:
        case "value":
            console.print(render_value(outcome.name, outcome.value, precision))  # type: ignore[arg-type]
        case "message":
            console.print(Text(outcome.text or ""))
        case "vars":
            console.print(render_vars(session.variables, precision))
        case "help":
            console.print(render_help())


def run(console: Console, precision: int) -> int:
    session = Session()
    console.print(Text(BANNER, style="dim"))
    while True:
        try:
            line = console.input("[bold cyan]>>> [/]")
        except EOFError:          # Ctrl-D
            console.print()
            return 0
        except KeyboardInterrupt:  # Ctrl-C cancels the line, not the session
            console.print("^C")
            continue

        try:
            stmt = parse(line)
            if stmt is None:
                continue
            outcome = session.execute(stmt)
        except _USER_ERRORS as exc:
            console.print(render_error(exc))
            continue

        if outcome.kind == "quit":
            return 0
        _show(console, session, outcome, precision)


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="matrix", description="Interactive matrix calculator")
    ap.add_argument("--precision", type=int, default=DEFAULT_PRECISION,
                    help="significant digits for floats (default: %(default)s)")
    args = ap.parse_args(argv)
    if not 1 <= args.precision <= 17:
        ap.error("--precision must be between 1 and 17")
    return run(Console(), args.precision)
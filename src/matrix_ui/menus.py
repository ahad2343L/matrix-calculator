"""Menu rendering and the table of operations the backend supports."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Literal, Sequence

from matrixlab import Matrix
from rich import box
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from .display import show_error
from .prompts import Cancelled, ask
from .styles import PANEL_WIDTH

Arity = Literal["binary", "unary", "scalar"]
Result = Matrix | int | float


@dataclass(frozen=True, slots=True)
class Operation:
    title: str
    arity: Arity
    run: Callable[..., Result]  # calls the backend; no math lives here


# Only what matrixlab.Matrix actually provides.
OPERATIONS: tuple[Operation, ...] = (
    Operation("Addition", "binary", lambda a, b: a + b),
    Operation("Subtraction", "binary", lambda a, b: a - b),
    Operation("Matrix Multiplication", "binary", lambda a, b: a @ b),
    Operation("Element-wise Multiplication", "binary", lambda a, b: a.hadamard(b)),
    Operation("Scalar Multiplication", "scalar", lambda a, k: a * k),
    Operation("Transpose", "unary", lambda a: a.T),
    Operation("Inverse", "unary", lambda a: a.inverse()),
    Operation("Determinant", "unary", lambda a: a.determinant()),
)


def render_menu(title: str, labels: Sequence[str], back_label: str) -> Panel:
    grid = Table.grid(padding=(0, 1))
    grid.add_column()
    grid.add_column()
    for i, label in enumerate(labels, start=1):
        grid.add_row(Text(f"[{i}]", style="accent"), Text(label))
    grid.add_row(Text("[0]", style="accent"), Text(back_label))
    return Panel(
        grid, title=title, box=box.ROUNDED,
        border_style="accent", padding=(1, 2), width=PANEL_WIDTH,
    )


def choose(console: Console, title: str, labels: Sequence[str],
           back_label: str = "Back") -> int:
    """Show a menu and return 1..len(labels), or 0 for back/cancel."""
    console.print(render_menu(title, labels, back_label))
    while True:
        try:
            text = ask(console, "Select an option")
        except Cancelled:
            return 0
        if text.isdecimal() and 0 <= int(text) <= len(labels):
            return int(text)
        show_error(console, f"Please enter a number from 0 to {len(labels)}.")
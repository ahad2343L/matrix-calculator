"""Presentation of matrices and results. No math and no input here."""
from __future__ import annotations

from typing import Sequence

import numpy as np
from matrixlab import Matrix
from rich import box
from rich.console import Console, Group, RenderableType
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from .styles import PANEL_WIDTH

Scalar = int | float
Labelled = tuple[str, "Matrix | Scalar"]


def format_number(x: Scalar | np.number, precision: int) -> str:
    if isinstance(x, (bool, np.bool_)):
        return str(x)
    if isinstance(x, (int, np.integer)):
        return str(int(x))
    val = float(x)
    if val == 0.0:
        val = 0.0  # normalize -0.0 so it never renders as "-0"
    formatted = f"{val:.{precision}g}"
    return "0" if formatted == "-0" else formatted


def matrix_table(m: Matrix, precision: int) -> Table:
    rows, cols = m.shape
    table = Table(
        show_header=False,
        box=box.ROUNDED,
        padding=(0, 1),
        caption=f"{rows} × {cols}",
        caption_style="muted",
    )
    for _ in range(cols):
        table.add_column(justify="right")
    for row in m.data.tolist():
        table.add_row(*(format_number(x, precision) for x in row))
    return table


def result_panel(title: str, inputs: Sequence[Labelled],
                 result: Matrix | Scalar, precision: int) -> Panel:
    parts: list[RenderableType] = []
    for label, value in inputs:
        if isinstance(value, Matrix):
            parts += [Text(f"{label}:", style="accent"), matrix_table(value, precision)]
        else:
            parts.append(Text(f"{label}: {format_number(value, precision)}", style="accent"))
        parts.append(Text())

    if isinstance(result, Matrix):
        rows, cols = result.shape
        shown: RenderableType = matrix_table(result, precision)
        dims = f"{rows} × {cols}  ({result.data.dtype})"
    else:
        shown = Text(format_number(result, precision), style="bold")
        dims = "scalar"

    parts += [
        Text("RESULT:", style="ok"),
        shown,
        Text(),
        Text.assemble(("Dimensions: ", "muted"), dims),
        Text.assemble(("Status:     ", "muted"), ("✓ Success", "ok")),
    ]
    return Panel(
        Group(*parts),
        title=f"OPERATION: {title.upper()}",
        border_style="accent",
        padding=(1, 2),
        width=PANEL_WIDTH,
    )


def show_error(console: Console, message: str) -> None:
    # Text (not a markup string) so '[' in user input can't break rendering.
    console.print(Text(f"✗ {message}", style="error"))
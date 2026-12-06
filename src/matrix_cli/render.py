"""Values -> rich renderables. The only module that knows about formatting."""
from __future__ import annotations

from typing import Mapping

from rich import box
from rich.console import Group, RenderableType
from rich.table import Table
from rich.text import Text

from matrixlab import Matrix

DEFAULT_PRECISION = 6
MAX_ROWS = 20
MAX_COLS = 10

HELP_TEXT = """\
Matrices      A = [1 2; 3 4]        rows split by ';', entries by space or ','
Operators     +  -                  matrix +/- matrix
              @                     matrix product
              .*                    element-wise product
              *                     scalar * matrix (either order)
Functions     inv(A)  T(A)          inverse, transpose
Nesting       C = (A + B) @ inv(A)  parentheses and unary minus work
Result        a bare expression is stored in 'ans'
Commands      vars                  list variables
              del A [B ...]         delete variables
              clear                 delete all variables
              help                  this text
              quit | exit | Ctrl-D  leave
"""


def _fmt(x: int | float, precision: int) -> str:
    return str(x) if isinstance(x, int) else f"{x:.{precision}g}"


def _matrix_table(m: Matrix, precision: int) -> Table:
    data = m.data
    rows, cols = data.shape
    shown_r, shown_c = min(rows, MAX_ROWS), min(cols, MAX_COLS)
    extra_col = cols > shown_c

    table = Table(
        show_header=False,
        box=box.ROUNDED,
        padding=(0, 1),
        caption=f"{rows}×{cols} {data.dtype}",
    )
    for _ in range(shown_c):
        table.add_column(justify="right")
    if extra_col:
        table.add_column(justify="center")

    for row in data[:shown_r, :shown_c].tolist():
        cells = [_fmt(x, precision) for x in row]
        if extra_col:
            cells.append("…")
        table.add_row(*cells)
    if rows > shown_r:
        table.add_row(*(["⋮"] * (shown_c + extra_col)))
    return table


def render_value(name: str, value: Matrix | int | float,
                 precision: int = DEFAULT_PRECISION) -> RenderableType:
    if isinstance(value, Matrix):
        return Group(Text(f"{name} ="), _matrix_table(value, precision))
    return Text(f"{name} = {_fmt(value, precision)}")


def render_vars(variables: Mapping[str, Matrix | int | float],
                precision: int = DEFAULT_PRECISION) -> RenderableType:
    if not variables:
        return Text("(no variables)", style="dim")
    table = Table(box=box.SIMPLE_HEAD)
    table.add_column("name")
    table.add_column("type")
    table.add_column("value", justify="right")
    for name, v in variables.items():
        if isinstance(v, Matrix):
            rows, cols = v.shape
            table.add_row(name, f"matrix {rows}×{cols}", "")
        else:
            table.add_row(name, type(v).__name__, _fmt(v, precision))
    return table


def render_error(exc: BaseException) -> Text:
    return Text(f"error: {exc}", style="red")  # Text, so '[...]' in messages isn't read as markup


def render_help() -> Text:
    return Text(HELP_TEXT)
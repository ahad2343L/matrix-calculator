"""Interactive matrix entry: dimensions -> rows -> preview -> confirm/edit/cancel."""
from __future__ import annotations

from matrixlab import Matrix, MatrixError
from rich.console import Console
from rich.text import Text

from .display import Scalar, matrix_table, show_error
from .menus import choose
from .prompts import Cancelled, ask, ask_int, parse_row
from .styles import MAX_DIM


def _read_rows(console: Console, rows: int, cols: int) -> list[list[Scalar]]:
    data: list[list[Scalar]] = []
    for i in range(1, rows + 1):
        while True:  # a bad row is re-asked, so earlier rows are never lost
            text = ask(console, f"Row {i}")
            try:
                data.append(parse_row(text, cols))
                break
            except ValueError as exc:
                show_error(console, str(exc))
    return data


def enter_matrix(console: Console, label: str, precision: int) -> Matrix:
    """Return a confirmed Matrix. Raises Cancelled if the user backs out."""
    while True:
        console.print(Text(f"\nMatrix {label}", style="title"))
        rows = ask_int(console, "Number of rows", 1, MAX_DIM)
        cols = ask_int(console, "Number of columns", 1, MAX_DIM)
        console.print(Text(
            f"Enter {rows} row(s) of {cols} value(s), separated by spaces or commas.",
            style="muted",
        ))
        data = _read_rows(console, rows, cols)

        try:
            matrix = Matrix(data)
        except (MatrixError, TypeError) as exc:
            show_error(console, f"Cannot build matrix: {exc}")
            continue

        console.print(Text("\nMatrix Preview:", style="accent"))
        console.print(matrix_table(matrix, precision))
        choice = choose(console, f"Matrix {label}", ["Confirm", "Edit"], "Cancel")
        if choice == 1:
            return matrix
        if choice == 0:
            raise Cancelled
        # choice == 2: edit -> start this matrix over
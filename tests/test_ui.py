import io

import numpy as np
import pytest
from rich.console import Console

from matrixlab import Matrix
from matrix_ui.app import USER_ERRORS, run_operation
from matrix_ui.display import format_number, result_panel
from matrix_ui.matrix_input import enter_matrix
from matrix_ui.menus import OPERATIONS, Operation
from matrix_ui.prompts import INT64_MAX, INT64_MIN, parse_number, parse_row
from matrix_ui.styles import THEME


def _recording_console(inputs: list[str]) -> Console:
    it = iter(inputs)
    console = Console(file=io.StringIO(), theme=THEME, force_terminal=False)
    console.input = lambda prompt="": next(it)  # type: ignore[method-assign]
    return console


def test_parse_number_and_row_int64_bounds():
    assert parse_number("42") == 42
    assert parse_number(str(INT64_MIN)) == INT64_MIN
    assert parse_number(str(INT64_MAX)) == INT64_MAX
    assert parse_number("1e20") == 1e20

    with pytest.raises(ValueError, match="64-bit range"):
        parse_number(str(10**20))
    with pytest.raises(ValueError, match="64-bit range"):
        parse_number(str(INT64_MIN - 1))
    with pytest.raises(ValueError, match="64-bit range"):
        parse_number(str(INT64_MAX + 1))
    with pytest.raises(ValueError, match="finite"):
        parse_number("inf")
    with pytest.raises(ValueError, match="finite"):
        parse_number("nan")
    with pytest.raises(ValueError, match="not a number"):
        parse_number("abc")

    assert parse_row("1, 2 3", 3) == [1, 2, 3]
    with pytest.raises(ValueError, match="expected 2 value"):
        parse_row("1 2 3", 2)


def test_enter_matrix_reasks_only_bad_row_on_large_int():
    # Row 1 succeeds, Row 2 fails with 10**20 and is re-asked without losing Row 1.
    console = _recording_console([
        "2",                 # rows
        "2",                 # cols
        "1 2",               # Row 1 (kept)
        str(10**20) + " 4",  # Row 2 (invalid)
        "3 4",               # Row 2 retry
        "1",                 # Confirm
    ])
    m = enter_matrix(console, "A", precision=6)
    assert m == Matrix([[1, 2], [3, 4]])
    output = console.file.getvalue()  # type: ignore[attr-defined]
    assert "64-bit range" in output
    assert "Cannot build matrix" not in output


def test_format_number_and_negative_zero_rendering():
    assert format_number(-0.0, 6) == "0"
    assert format_number(0.0, 6) == "0"
    assert format_number(np.float64(-0.0), 6) == "0"
    assert format_number(np.int64(7), 6) == "7"
    assert format_number(True, 6) == "True"

    inv = Matrix([[0.0, -1.0], [1.0, 0.0]]).inverse()
    console = Console(file=io.StringIO(), theme=THEME, force_terminal=False)
    console.print(result_panel("Inverse", [("Matrix A", Matrix([[0.0, -1.0], [1.0, 0.0]]))], inv, 6))
    rendered = console.file.getvalue()  # type: ignore[attr-defined]
    assert "-0" not in rendered


def test_result_panel_for_determinant_scalar():
    m = Matrix([[1, 2], [3, 4]])
    console = Console(file=io.StringIO(), theme=THEME, force_terminal=False)
    console.print(result_panel("Determinant", [("Matrix A", m)], m.determinant(), 6))
    rendered = console.file.getvalue()  # type: ignore[attr-defined]
    assert "-2" in rendered
    assert "scalar" in rendered


def test_user_errors_does_not_swallow_type_error():
    assert TypeError not in USER_ERRORS

    buggy_op = Operation("Buggy", "unary", lambda a: a + "bad")
    console = _recording_console(["1", "1", "1", "1"])
    with pytest.raises(TypeError):
        run_operation(console, buggy_op, precision=6)


def test_scalar_multiplication_ui_flow_reprompts_large_int():
    scalar_op = next(op for op in OPERATIONS if op.title == "Scalar Multiplication")
    console = _recording_console([
        "1",          # rows
        "2",          # cols
        "1 2",        # Row 1
        "1",          # Confirm
        str(10**20),  # Scalar k (out of int64 range -> re-prompted)
        "3",          # Scalar k retry
        "",           # pause()
    ])
    run_operation(console, scalar_op, precision=6)
    rendered = console.file.getvalue()  # type: ignore[attr-defined]
    assert "64-bit range" in rendered
    assert "✓ Success" in rendered

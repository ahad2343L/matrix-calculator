from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable

import numpy as np

from .errors import MatrixError


@dataclass(frozen=True, slots=True)
class Rule:
    """One validation check. `ok` returns True when the value passes."""
    name: str
    ok: Callable[[Any], bool]
    exc: type[Exception]
    msg: Callable[[Any, str], str]  # called only on failure


IS_NDARRAY = Rule(
    "ndarray",
    lambda M: isinstance(M, np.ndarray),
    TypeError,
    lambda M, n: f"{n} must be a numpy.ndarray, got {type(M).__name__}",
)

NON_EMPTY = Rule(
    "non_empty",
    lambda M: M.size > 0,
    MatrixError,
    lambda M, n: f"{n} must not be empty, got shape {M.shape}",
)

# kind: i=signed int, u=unsigned int, f=float. Excludes bool, complex, str, object.
NUMERIC_DTYPE = Rule(
    "numeric_dtype",
    lambda M: M.dtype.kind in "iuf",
    TypeError,
    lambda M, n: f"{n} must have an integer or float dtype, got {M.dtype}",
)

FINITE = Rule(
    "finite",
    lambda M: M.dtype.kind != "f" or bool(np.isfinite(M).all()),
    MatrixError,
    lambda M, n: f"{n} contains NaN or inf",
)

SQUARE = Rule(
    "square",
    lambda M: M.ndim == 2 and M.shape[0] == M.shape[1],
    MatrixError,
    lambda M, n: f"{n} must be square, got shape {M.shape}",
)


def has_ndim(ndim: int) -> Rule:
    """Rule factory: array must have exactly `ndim` dimensions."""
    return Rule(
        f"ndim_{ndim}",
        lambda M: M.ndim == ndim,
        MatrixError,
        lambda M, n: f"{n} must be {ndim}D, got {M.ndim}D with shape {M.shape}",
    )
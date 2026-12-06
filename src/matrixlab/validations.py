from __future__ import annotations

from numpy.typing import NDArray
import numpy as np

from .rules import FINITE, IS_NDARRAY, NON_EMPTY, NUMERIC_DTYPE, SQUARE, has_ndim
from .validator import Validator

Matrix = NDArray[np.number]

_BASE = Validator(IS_NDARRAY, NON_EMPTY, NUMERIC_DTYPE, FINITE)

# ndim must be checked right after IS_NDARRAY and before NON_EMPTY/etc.,
# so build the ordered chains explicitly.
MATRIX = Validator(IS_NDARRAY, has_ndim(2), NON_EMPTY, NUMERIC_DTYPE, FINITE)
SQUARE_MATRIX = MATRIX.extend(SQUARE)
VECTOR = Validator(IS_NDARRAY, has_ndim(1), NON_EMPTY, NUMERIC_DTYPE, FINITE)


def validate_matrix(M: object, name: str, *, square: bool = False) -> Matrix:
    return (SQUARE_MATRIX if square else MATRIX)(M, name)
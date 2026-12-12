from __future__ import annotations

import math
import numbers
from typing import Any

import numpy as np
from numpy.typing import ArrayLike, NDArray

from .errors import MatrixError, SingularMatrixError
from .validations import validate_matrix


def _to_finite_float(scalar: Any) -> float:
    """Convert a real scalar to a finite Python float, raising MatrixError otherwise."""
    try:
        val = float(scalar)
    except OverflowError:
        raise MatrixError("Scalar is too large to represent") from None
    if not math.isfinite(val):
        raise MatrixError("Scalar must be finite")
    return val


def _normalize_scalar(scalar: Any) -> int | float | np.number:
    """Validate finiteness and convert non-NumPy real scalars (e.g. Fraction) to float."""
    if isinstance(scalar, (int, np.integer)):
        return scalar
    val = _to_finite_float(scalar)
    return scalar if isinstance(scalar, np.floating) else val


def _int_determinant(data: NDArray[np.integer]) -> int:
    """Compute the exact determinant of an integer matrix via the Bareiss algorithm."""
    n = data.shape[0]
    M: list[list[int]] = [list(row) for row in data.tolist()]
    sign = 1
    prev = 1
    for k in range(n - 1):
        if M[k][k] == 0:
            swap = next((i for i in range(k + 1, n) if M[i][k] != 0), None)
            if swap is None:
                return 0
            M[k], M[swap] = M[swap], M[k]
            sign = -sign
        pivot = M[k][k]
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                M[i][j] = (M[i][j] * pivot - M[i][k] * M[k][j]) // prev
        prev = pivot
    return sign * M[n - 1][n - 1]


class Matrix:

    __slots__ = ("_data",)
    __hash__ = None  # defines __eq__, so it is unhashable

    def __init__(self, data: ArrayLike) -> None:
        arr = np.array(data)
        validate_matrix(arr, "data")
        arr.setflags(write=False)
        self._data = arr


    @property
    def shape(self) -> tuple[int, int]:
        return self._data.shape

    @property
    def data(self) -> NDArray[np.number]:

        return self._data

    @property
    def T(self) -> Matrix:
        return Matrix(self._data.T)

    def _require_same_shape(self, other:Matrix) -> None:
        if self.shape != other.shape:
            raise MatrixError(f"Shape mismatch: {self.shape} vs {other.shape}")

    def __add__(self, other:Any) -> Matrix:
        if not isinstance(other, Matrix):
            return NotImplemented
        self._require_same_shape(other)
        return Matrix(np.add(self._data, other._data))


    def __sub__(self, other:Any) -> Matrix:
        if not isinstance(other, Matrix):
            return NotImplemented
        self._require_same_shape(other)
        return Matrix(np.subtract(self._data, other._data))

    def __matmul__(self, other:Any) -> Matrix:
        if not isinstance(other, Matrix):
            return NotImplemented
        if self.shape[1] != other.shape[0]:
            raise MatrixError(
                f"Cannot multiply shapes {self.shape} and {other.shape}: "
                f"{self.shape[1]} != {other.shape[0]}"
            )
        return Matrix(np.matmul(self._data, other._data))

    def __mul__(self, scalar: Any) -> Matrix:
        if isinstance(scalar, (bool, np.bool_)) or not isinstance(scalar, numbers.Real):
            return NotImplemented
        norm = _normalize_scalar(scalar)
        try:
            return Matrix(np.multiply(self._data, norm))
        except OverflowError:
            # Python int outside self._data's integer dtype bounds (e.g., 10**20 or uint64 * -1).
            return Matrix(np.multiply(self._data, _to_finite_float(norm)))
    
    __rmul__ = __mul__  # allows `3 * M`

    def hadamard(self, other:Matrix) -> Matrix:
        if not isinstance(other, Matrix):
            raise TypeError(f"Expected Matrix, got {type(other).__name__}")
        self._require_same_shape(other)
        return Matrix(np.multiply(self._data, other._data))

    def determinant(self) -> int | float:
        if self.shape[0] != self.shape[1]:
            raise MatrixError(f"Determinant needs a square matrix, got shape {self.shape}")
        if self._data.dtype.kind in "iu":
            return _int_determinant(self._data)
        with np.errstate(over="ignore"):
            det = float(np.linalg.det(self._data.astype(np.float64)))
        if not np.isfinite(det):
            raise MatrixError("Determinant is too large to represent")
        return det

    def inverse(self, max_cond: float | None = None) -> Matrix:
        if self.shape[0] != self.shape[1]:
            raise MatrixError(f"Matrix must be square, got shape {self.shape}")
        limit = max_cond if max_cond is not None else 1.0 / np.finfo(np.float64).eps
        M = self._data.astype(np.float64)
        try:
            cond = np.linalg.cond(M)
            if not np.isfinite(cond) or cond > limit:
                raise SingularMatrixError(
                    f"Matrix is singular or ill-conditioned (cond={cond:.3e})"
                )
            inv = np.linalg.inv(M)
        except np.linalg.LinAlgError as e:
            raise SingularMatrixError(f"Matrix is not invertible: {e}") from e
        if not np.isfinite(inv).all():
            raise SingularMatrixError("Matrix inverse overflowed (entries too small)")
        return Matrix(inv)


    def __eq__(self, other:object) -> bool:
        if not isinstance(other, Matrix):
            return NotImplemented
        return np.array_equal(self._data, other._data)

    def __repr__(self) -> str:
        return f"Matrix({self._data.tolist()})"

    def __str__(self) -> str:
        return str(self._data)        

        

        
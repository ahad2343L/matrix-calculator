from __future__ import annotations

import numbers
from typing import Any

import numpy as np
from numpy.typing import ArrayLike, NDArray

from .errors import MatrixError, SingularMatrixError
from .validations import validate_matrix

class Matrix:

    ____slots__ = ("_data",)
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
        return Matrix(np.subtract(self._data, other.data))

    def __matmul__(self, other:Any) -> Matrix:
        if not isinstance(other, Matrix):
            return NotImplemented
        if self.shape[1] != other.shape[0]:
            raise MatrixError(
                f"Cannot multiply shapes {self.shape} and {other.shape}: "
                f"{self.shape[1]} != {other.shape[0]}"
            )
        return Matrix(np.matmul(self._data, other._data))

    def __mul__(self, scaler: Any) -> Matrix:

        if isinstance(scaler, (bool, np.bool_)) or not isinstance(scaler, numbers.Real):
            return NotImplemented
        if not np.isfinite(scaler):
            raise MatrixError("Scaler must be finite")
        return Matrix(np.multiply(self._data, scaler))
    
    __rmul__ = __mul__  # allows `3 * M`

    def hadamard(self, other:Matrix) -> Matrix:
        if not isinstance(other, Matrix):
            raise TypeError(f"Expected Matrix, got {type(other).__name__}")
        self._require_same_shape(other)
        return Matrix(np.multiply(self._data, other._data))

    def determinant(self) -> float:
        if self.shape[0] != self.shape[1]:
            raise MatrixError(f"Determinant needs a square matrix, got shape {self.shape}")
        det = float(np.linalg.det(self._data.astype(np.float64)))
        if not np.isfinite(det):
             raise MatrixError("Determinant is too large to represent")
        return round(det) if self._data.dtype.kind in "iu" else det
        
        
        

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
            return Matrix(np.linalg.inv(M))
        except np.linalg.LinAlgError as e:
            raise SingularMatrixError(f"Matrix is not invertible: {e}") from e


    def __eq__(self, other:object) -> bool:
        if not isinstance(other, Matrix):
            return NotImplemented
        return np.array_equal(self._data, other._data)

    def __repr__(self) -> str:
        return f"Matrix({self._data.tolist()})"

    def __str__(self) -> str:
        return str(self._data)        

        

        
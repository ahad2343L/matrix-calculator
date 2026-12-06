# from __future__ import annotations

# import numbers
# from typing import Callable

# import numpy as np
# from numpy.typing import NDArray

# Matrix = NDArray[np.number]


# class MatrixError(ValueError):
#     """Raised when matrix inputs are structurally invalid."""

# class SingularMatrixError(MatrixError):
#     """Raised when a matrix is singular or numerically ill-conditioned."""


# A = np.array([
#     [1, 2, 3],
#     [2, 3, 4],
#     [3, 2, 1]
# ])

# B = np.array([
#     [1, 4, 5],
#     [6, 7, 8],
#     [3, 2, 1]
# ])

# a = "2"

# def matrix_add(A:NDArray[np.int64], B:NDArray[np.int64]):
#     if A.shape != B.shape:
#         raise ValueError("Matrices must have the same shape")

#     return np.add(A, B)


# def matrix_subtract(A:NDArray[np.int64], B:NDArray[np.int64]):
#     if A.shape != B.shape:
#         raise ValueError("Matrices must have the same shape")

#     return np.subtract(A, B)


# def matrix_multiplication(A:NDArray[np.int64], B:NDArray[np.int64]):
#     if A.shape[1] != B.shape[0]:
#         raise ValueError(f"Cannot multiply shapes {A.shape} and {B.shape}: {A.shape[1]} != {B.shape[0]}")
#     return np.matmul(A, B)

# def eliment_wise_multiplication(A:NDArray[np.int64], B:NDArray[np.int64]):
#     if A.shape != B.shape:
#         raise ValueError(f"Shape mismatch: {A.shape} vs {B.shape}")
#     return np.multiply(A, B)

# def scaler_multiplication(A:NDArray[np.int64],scalar:int|np.int64):
#     if not isinstance(scalar, (int, float, np.integer)) or isinstance(scalar, bool):
#        raise TypeError(f"Expected an integer scalar, got {type(scalar).__name__}")
#     return np.multiply(A, scalar) 

# def transpose_mat(A:NDArray[np.int64]) -> NDArray[np.int64]:
#     return np.transpose(A)

# def inverse_mat(A:NDArray[np.int64]) -> NDArray[np.int64]:
#     return np.linalg.inv(A)

# if __name__ == "__main__":
#     print(transpose_mat(A))

# import numpy as np
# from matrixlab import Matrix, MatrixError, SingularMatrixError

# A = Matrix([[1, 2], [2, 4]])          # from a list
# B = Matrix(np.array([[5, 6], [7, 8]]))  # or from an ndarray

# print(A + B)            # [[ 6  8] [10 12]]
# print(A - B)
# print(A @ B)            # matrix multiplication
# print(A.hadamard(B))    # element-wise
# print(A * 3, 3 * A)     # scalar, both orders
# print(A.T)              # transpose
# print(A.inverse())      # float64 result

from matrix_ui import main

if __name__ == "__main__":
    raise SystemExit(main())
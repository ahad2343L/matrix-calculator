class MatrixError(ValueError):
    """Raised when matrix inputs are structurally invalid."""


class SingularMatrixError(MatrixError):
    """Raised when a matrix is singular or numerically ill-conditioned."""
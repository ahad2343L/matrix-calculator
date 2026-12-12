from fractions import Fraction

import numpy as np
import pytest

from matrixlab import Matrix, MatrixError, SingularMatrixError
from matrixlab.validations import validate_matrix


def test_slots_enabled_no_instance_dict():
    m = Matrix([[1, 2], [3, 4]])
    assert not hasattr(m, "__dict__")
    with pytest.raises(AttributeError):
        m.extra = 123  # type: ignore[attr-defined]


def test_construction_and_validation():
    m = Matrix([[1, 2], [3, 4]])
    assert m.shape == (2, 2)
    assert m.data.flags.writeable is False

    with pytest.raises(TypeError):
        Matrix([[True, False], [False, True]])
    with pytest.raises(TypeError):
        Matrix([["a", "b"], ["c", "d"]])
    with pytest.raises(MatrixError):
        Matrix([1, 2, 3])
    with pytest.raises(MatrixError):
        Matrix([[]])
    with pytest.raises(MatrixError):
        Matrix([[1.0, float("nan")], [0.0, 1.0]])
    with pytest.raises(MatrixError):
        Matrix([[1.0, float("inf")], [0.0, 1.0]])

    sq = validate_matrix(np.array([[1, 2], [3, 4]]), "sq", square=True)
    assert sq.shape == (2, 2)
    with pytest.raises(MatrixError):
        validate_matrix(np.array([[1, 2, 3], [4, 5, 6]]), "rect", square=True)


def test_basic_arithmetic_and_transpose():
    a = Matrix([[1, 2], [3, 4]])
    b = Matrix([[5, 6], [7, 8]])

    assert a + b == Matrix([[6, 8], [10, 12]])
    assert b - a == Matrix([[4, 4], [4, 4]])
    assert a @ b == Matrix([[19, 22], [43, 50]])
    assert a.hadamard(b) == Matrix([[5, 12], [21, 32]])
    assert a.T == Matrix([[1, 3], [2, 4]])
    assert a * 3 == Matrix([[3, 6], [9, 12]])
    assert 3 * a == Matrix([[3, 6], [9, 12]])

    with pytest.raises(MatrixError):
        _ = a + Matrix([[1, 2, 3], [4, 5, 6]])
    with pytest.raises(MatrixError):
        _ = a - Matrix([[1, 2, 3], [4, 5, 6]])
    with pytest.raises(MatrixError):
        _ = a @ Matrix([[1, 2], [3, 4], [5, 6]])
    with pytest.raises(MatrixError):
        a.hadamard(Matrix([[1, 2, 3], [4, 5, 6]]))


def test_scalar_multiplication_edge_cases():
    m = Matrix([[1, 2], [3, 4]])

    # Fraction scalar
    res_frac = m * Fraction(1, 2)
    assert res_frac == Matrix([[0.5, 1.0], [1.5, 2.0]])
    assert Fraction(1, 2) * m == res_frac

    # Large Python int outside int64 range
    res_big = m * (10**20)
    assert np.allclose(res_big.data, np.array([[1e20, 2e20], [3e20, 4e20]]))

    # Too large to represent as float
    with pytest.raises(MatrixError, match="Scalar is too large to represent"):
        _ = m * (10**400)
    with pytest.raises(MatrixError, match="Scalar is too large to represent"):
        _ = m * Fraction(10**400, 1)

    # Non-finite floats
    with pytest.raises(MatrixError, match="Scalar must be finite"):
        _ = m * float("inf")
    with pytest.raises(MatrixError, match="Scalar must be finite"):
        _ = m * float("nan")

    # Booleans and invalid scalar types
    with pytest.raises(TypeError):
        _ = m * True
    with pytest.raises(TypeError):
        _ = m * np.bool_(True)
    with pytest.raises(TypeError):
        _ = m * "2"  # type: ignore[operator]

    # Narrow/unsigned integer dtype overflow fallback
    u = Matrix(np.array([[1, 2]], dtype=np.uint64))
    assert u * -1 == Matrix([[-1.0, -2.0]])


def test_determinant_exact_integers_and_floats():
    # 1x1, 2x2, 3x3 integer matrices return Python int
    d1 = Matrix([[7]]).determinant()
    assert d1 == 7 and type(d1) is int

    d2 = Matrix([[1, 2], [3, 4]]).determinant()
    assert d2 == -2 and type(d2) is int

    # Zero-pivot row swap case: 0 - 1*(6 - 12) + 2*(5 - 0) = 16
    d_swap = Matrix([[0, 1, 2], [1, 0, 3], [4, 5, 6]]).determinant()
    assert d_swap == 16 and type(d_swap) is int

    # Multi-step swaps and negative pivots across 1x1..5x5 match numpy for small ints
    rng = np.random.default_rng(42)
    for n in range(1, 6):
        for _ in range(10):
            arr = rng.integers(-5, 6, size=(n, n))
            assert Matrix(arr).determinant() == round(float(np.linalg.det(arr)))

    # Singular integer matrix
    d_sing = Matrix([[1, 2, 3], [2, 3, 4], [3, 2, 1]]).determinant()
    assert d_sing == 0 and type(d_sing) is int

    # Large integers where float64 loses precision
    d_large = Matrix([[10**9, 1], [1, 10**9]]).determinant()
    assert d_large == 999999999999999999 and type(d_large) is int

    # Even larger 3x3 exact determinant exceeding float64 precision
    m_huge = Matrix([[10**15, 2, 3], [1, 10**15, 4], [5, 6, 10**15]])
    expected = (
        10**15 * (10**30 - 24)
        - 2 * (10**15 - 20)
        + 3 * (6 - 5 * 10**15)
    )
    assert m_huge.determinant() == expected

    # Float matrix returns float
    d_float = Matrix([[1.5, 0.5], [0.5, 1.5]]).determinant()
    assert isinstance(d_float, float) and np.isclose(d_float, 2.0)

    # Non-square matrix
    with pytest.raises(MatrixError):
        Matrix([[1, 2, 3], [4, 5, 6]]).determinant()

    # Float determinant overflow
    with pytest.raises(MatrixError, match="too large"):
        Matrix([[1e200, 0.0], [0.0, 1e200]]).determinant()


def test_inverse_and_subnormal_overflow():
    m = Matrix([[1, 2], [3, 4]])
    inv = m.inverse()
    assert np.allclose(inv.data, np.array([[-2.0, 1.0], [1.5, -0.5]]))

    with pytest.raises(MatrixError):
        Matrix([[1, 2, 3], [4, 5, 6]]).inverse()
    with pytest.raises(SingularMatrixError):
        Matrix([[1, 2], [2, 4]]).inverse()
    with pytest.raises(SingularMatrixError):
        Matrix([[1e-309, 0.0], [0.0, 1e-309]]).inverse()

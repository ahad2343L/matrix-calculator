"""Variable store + evaluator. No printing, no input()."""
from __future__ import annotations

import operator
from dataclasses import dataclass
from types import MappingProxyType
from typing import Callable, Literal, Mapping

from matrixlab import Matrix

from .parser import (
    COMMANDS, Assign, BinOp, Call, Command, Expr, ExprStmt,
    MatrixLit, Neg, Num, Stmt, Var,
)

Value = Matrix | int | float


class EvalError(Exception):
    """Raised when a syntactically valid statement can't be evaluated."""


@dataclass(frozen=True, slots=True)
class Outcome:
    kind: Literal["value", "message", "vars", "help", "quit"]
    value: Value | None = None
    name: str | None = None
    text: str | None = None


_BINARY: dict[str, Callable[[Matrix, Matrix], Matrix]] = {
    "+": operator.add,
    "-": operator.sub,
    "@": operator.matmul,
    ".*": lambda a, b: a.hadamard(b),
}

_FUNCTIONS: dict[str, Callable[[Matrix], Matrix]] = {
    "inv": lambda m: m.inverse(),
    "T": lambda m: m.T,
}

RESERVED = COMMANDS | frozenset(_FUNCTIONS)


def _is_num(x: object) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def _kind(x: object) -> str:
    return "matrix" if isinstance(x, Matrix) else "scalar"


class Session:
    def __init__(self) -> None:
        self._vars: dict[str, Value] = {}

    @property
    def variables(self) -> Mapping[str, Value]:
        return MappingProxyType(self._vars)

    # ---------------------------- execution ---------------------------- #

    def execute(self, stmt: Stmt) -> Outcome:
        match stmt:
            case Assign(name, expr):
                if name in RESERVED:
                    raise EvalError(f"'{name}' is a reserved name")
                value = self._eval(expr)
                self._vars[name] = value
                return Outcome("value", value, name)
            case ExprStmt(expr):
                value = self._eval(expr)
                self._vars["ans"] = value
                return Outcome("value", value, "ans")
            case Command():
                return self._command(stmt)
        raise AssertionError(f"unhandled statement: {stmt!r}")

    def _command(self, cmd: Command) -> Outcome:
        match cmd.name:
            case "help":
                return Outcome("help")
            case "vars":
                return Outcome("vars")
            case "clear":
                self._vars.clear()
                return Outcome("message", text="all variables cleared")
            case "del":
                if not cmd.args:
                    raise EvalError("usage: del NAME [NAME ...]")
                missing = [n for n in cmd.args if n not in self._vars]
                if missing:  # check first so a bad `del` removes nothing
                    raise EvalError(f"undefined variable(s): {', '.join(missing)}")
                for n in cmd.args:
                    self._vars.pop(n, None)
                return Outcome("message", text=f"deleted {', '.join(cmd.args)}")
            case _:  # quit / exit
                return Outcome("quit")

    # ---------------------------- evaluation --------------------------- #

    def _eval(self, node: Expr) -> Value:
        match node:
            case Num(v):
                return v
            case Var(name):
                try:
                    return self._vars[name]
                except KeyError:
                    raise EvalError(f"undefined variable '{name}'") from None
            case MatrixLit(rows):
                return Matrix(rows)
            case Neg(operand):
                v = self._eval(operand)
                return -v if _is_num(v) else v * -1  # type: ignore[operator]
            case BinOp(op, left, right):
                return self._binary(op, self._eval(left), self._eval(right))
            case Call(name, args):
                return self._call(name, [self._eval(a) for a in args])
        raise AssertionError(f"unhandled node: {node!r}")

    @staticmethod
    def _binary(op: str, left: Value, right: Value) -> Value:
        lm, rm = isinstance(left, Matrix), isinstance(right, Matrix)

        if op == "*":
            if lm and rm:
                raise EvalError(
                    "'*' is scalar multiplication; use '@' for the matrix product "
                    "or '.*' for element-wise"
                )
            return left * right  # scalar*scalar, scalar*Matrix, Matrix*scalar

        if _is_num(left) and _is_num(right) and op in ("+", "-"):
            return left + right if op == "+" else left - right  # type: ignore[operator]

        if not (lm and rm):
            raise EvalError(
                f"'{op}' needs two matrices, got {_kind(left)} and {_kind(right)}"
            )
        return _BINARY[op](left, right)  # type: ignore[arg-type]

    @staticmethod
    def _call(name: str, args: list[Value]) -> Value:
        fn = _FUNCTIONS.get(name)
        if fn is None:
            raise EvalError(f"unknown function '{name}' (available: {', '.join(_FUNCTIONS)})")
        if len(args) != 1:
            raise EvalError(f"{name}() takes 1 argument, got {len(args)}")
        if not isinstance(args[0], Matrix):
            raise EvalError(f"{name}() needs a matrix, got a scalar")
        return fn(args[0])
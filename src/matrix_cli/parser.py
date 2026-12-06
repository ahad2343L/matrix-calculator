"""Text -> AST. Pure functions, no I/O, no eval()."""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import NamedTuple


class ParseError(Exception):
    """Raised when input text is not valid syntax."""


COMMANDS = frozenset({"help", "vars", "del", "clear", "quit", "exit"})

# ------------------------------- AST ---------------------------------- #

@dataclass(frozen=True, slots=True)
class Num:
    value: int | float

@dataclass(frozen=True, slots=True)
class Var:
    name: str

@dataclass(frozen=True, slots=True)
class MatrixLit:
    rows: tuple[tuple[int | float, ...], ...]

@dataclass(frozen=True, slots=True)
class Neg:
    operand: Expr

@dataclass(frozen=True, slots=True)
class BinOp:
    op: str
    left: Expr
    right: Expr

@dataclass(frozen=True, slots=True)
class Call:
    name: str
    args: tuple[Expr, ...]

Expr = Num | Var | MatrixLit | Neg | BinOp | Call


@dataclass(frozen=True, slots=True)
class Assign:
    name: str
    expr: Expr

@dataclass(frozen=True, slots=True)
class ExprStmt:
    expr: Expr

@dataclass(frozen=True, slots=True)
class Command:
    name: str
    args: tuple[str, ...]

Stmt = Assign | ExprStmt | Command

# ------------------------------ tokenizer ------------------------------ #

class Token(NamedTuple):
    kind: str   # NUM | NAME | OP | END
    text: str
    pos: int

_TOKEN_RE = re.compile(
    r"""
      (?P<WS>\s+)
    | (?P<NUM>(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?)
    | (?P<NAME>[A-Za-z_][A-Za-z_0-9]*)
    | (?P<OP>\.\*|[-+*@()\[\];,=])
    """,
    re.VERBOSE | re.ASCII,
)


def tokenize(line: str) -> list[Token]:
    tokens: list[Token] = []
    pos = 0
    while pos < len(line):
        m = _TOKEN_RE.match(line, pos)
        if m is None:
            raise ParseError(f"unexpected character {line[pos]!r} at column {pos + 1}")
        if m.lastgroup != "WS":
            tokens.append(Token(m.lastgroup, m.group(), m.start()))  # type: ignore[arg-type]
        pos = m.end()
    tokens.append(Token("END", "", len(line)))
    return tokens


def _to_number(text: str) -> int | float:
    return int(text) if text.isdigit() else float(text)

# ------------------------------- parser -------------------------------- #
# Grammar:
#   stmt   := NAME '=' expr | expr
#   expr   := term (('+' | '-') term)*
#   term   := unary (('*' | '@' | '.*') unary)*
#   unary  := ('-' | '+') unary | atom
#   atom   := NUM | NAME '(' [expr (',' expr)*] ')' | NAME | '(' expr ')' | matrix
#   matrix := '[' row (';' row)* ']'      row := element ([','] element)*

class _Parser:
    def __init__(self, tokens: list[Token]) -> None:
        self._t = tokens
        self._i = 0

    @property
    def cur(self) -> Token:
        return self._t[self._i]

    def _next(self) -> Token:
        tok = self.cur
        if tok.kind != "END":
            self._i += 1
        return tok

    def _at(self, *texts: str) -> bool:
        return self.cur.kind == "OP" and self.cur.text in texts

    def _error(self, msg: str) -> ParseError:
        tok = self.cur
        found = "end of input" if tok.kind == "END" else repr(tok.text)
        return ParseError(f"{msg}, found {found} at column {tok.pos + 1}")

    def _expect(self, text: str) -> None:
        if not self._at(text):
            raise self._error(f"expected '{text}'")
        self._next()

    # ---- statements ---- #

    def statement(self) -> Assign | ExprStmt:
        first, second = self._t[0], self._t[1]
        if first.kind == "NAME" and second.kind == "OP" and second.text == "=":
            self._next(); self._next()
            stmt: Assign | ExprStmt = Assign(first.text, self.expr())
        else:
            stmt = ExprStmt(self.expr())
        if self.cur.kind != "END":
            raise self._error("unexpected input")
        return stmt

    # ---- expressions ---- #

    def expr(self) -> Expr:
        node = self.term()
        while self._at("+", "-"):
            op = self._next().text
            node = BinOp(op, node, self.term())
        return node

    def term(self) -> Expr:
        node = self.unary()
        while self._at("*", "@", ".*"):
            op = self._next().text
            node = BinOp(op, node, self.unary())
        return node

    def unary(self) -> Expr:
        if self._at("-"):
            self._next()
            return Neg(self.unary())
        if self._at("+"):
            self._next()
            return self.unary()
        return self.atom()

    def atom(self) -> Expr:
        tok = self.cur
        if tok.kind == "NUM":
            self._next()
            return Num(_to_number(tok.text))
        if tok.kind == "NAME":
            self._next()
            return self._call(tok.text) if self._at("(") else Var(tok.text)
        if self._at("("):
            self._next()
            node = self.expr()
            self._expect(")")
            return node
        if self._at("["):
            return self._matrix()
        raise self._error("expected a value")

    def _call(self, name: str) -> Call:
        self._expect("(")
        args: list[Expr] = []
        if not self._at(")"):
            args.append(self.expr())
            while self._at(","):
                self._next()
                args.append(self.expr())
        self._expect(")")
        return Call(name, tuple(args))

    # ---- matrix literal ---- #

    def _matrix(self) -> MatrixLit:
        self._expect("[")
        rows = [self._row()]
        while self._at(";"):
            self._next()
            rows.append(self._row())
        self._expect("]")
        if len({len(r) for r in rows}) != 1:
            raise ParseError(f"ragged matrix: row lengths are {[len(r) for r in rows]}")
        return MatrixLit(tuple(rows))

    def _row(self) -> tuple[int | float, ...]:
        items = [self._element()]
        while True:
            if self._at(","):
                self._next()
                items.append(self._element())
            elif self.cur.kind == "NUM" or self._at("+", "-"):
                items.append(self._element())
            else:
                return tuple(items)

    def _element(self) -> int | float:
        sign = 1
        if self._at("+", "-"):
            sign = -1 if self._next().text == "-" else 1
        if self.cur.kind != "NUM":
            raise self._error("expected a number")
        return sign * _to_number(self._next().text)

# ------------------------------ public API ----------------------------- #

def parse(line: str) -> Stmt | None:
    """Parse one line. Returns None for a blank line."""
    tokens = tokenize(line)
    if tokens[0].kind == "END":
        return None

    first = tokens[0]
    if first.kind == "NAME" and first.text in COMMANDS:
        args = tokens[1:-1]
        if any(t.kind != "NAME" for t in args):
            raise ParseError(f"'{first.text}' takes only variable names")
        return Command(first.text, tuple(t.text for t in args))

    try:
        return _Parser(tokens).statement()
    except RecursionError:
        raise ParseError("expression is nested too deeply") from None
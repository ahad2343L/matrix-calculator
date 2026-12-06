"""Input helpers. Every prompt can be cancelled by typing q (or Ctrl-C / Ctrl-D)."""
from __future__ import annotations

import math
import re

from rich.console import Console

from .display import Scalar, show_error

CANCEL_WORDS = frozenset({"q", "quit", "cancel", "back"})
_SPLIT = re.compile(r"[,\s]+")


class Cancelled(Exception):
    """The user backed out of the current prompt."""


def ask(console: Console, prompt: str) -> str:
    try:
        text = console.input(f"[prompt]{prompt}:[/] ").strip()
    except (EOFError, KeyboardInterrupt):
        console.print()
        raise Cancelled from None
    if text.lower() in CANCEL_WORDS:
        raise Cancelled
    return text


def parse_number(text: str) -> Scalar:
    """Parse an int or a finite float; raise ValueError otherwise."""
    try:
        return int(text)
    except ValueError:
        pass
    try:
        value = float(text)
    except ValueError:
        raise ValueError(f"'{text}' is not a number") from None
    if not math.isfinite(value):
        raise ValueError(f"'{text}' is not a finite number")
    return value


def parse_row(text: str, cols: int) -> list[Scalar]:
    tokens = [t for t in _SPLIT.split(text) if t]
    if len(tokens) != cols:
        raise ValueError(f"expected {cols} value(s), got {len(tokens)}")
    return [parse_number(t) for t in tokens]


def ask_int(console: Console, prompt: str, low: int, high: int) -> int:
    while True:
        text = ask(console, f"{prompt} ({low}-{high})")
        try:
            value = int(text)
        except ValueError:
            show_error(console, f"'{text}' is not a whole number")
            continue
        if low <= value <= high:
            return value
        show_error(console, f"Please enter a number from {low} to {high}.")


def ask_number(console: Console, prompt: str) -> Scalar:
    while True:
        text = ask(console, prompt)
        try:
            return parse_number(text)
        except ValueError as exc:
            show_error(console, str(exc))


def pause(console: Console) -> None:
    try:
        console.input("[muted]Press Enter to continue...[/]")
    except (EOFError, KeyboardInterrupt):
        console.print()
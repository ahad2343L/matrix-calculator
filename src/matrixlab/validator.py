from __future__ import annotations

from typing import Any

from .rules import Rule


class Validator:
    """Runs rules in order and raises on the first failure.

    Order is part of the contract: a rule may assume all earlier rules passed
    (e.g. `has_ndim` assumes the value is already an ndarray).
    """

    __slots__ = ("_rules",)

    def __init__(self, *rules: Rule) -> None:
        self._rules: tuple[Rule, ...] = rules

    def extend(self, *rules: Rule) -> Validator:
        """Return a new Validator with extra rules appended. Does not mutate self."""
        return Validator(*self._rules, *rules)

    def __call__(self, value: Any, name: str) -> Any:
        for rule in self._rules:
            if not rule.ok(value):
                raise rule.exc(rule.msg(value, name))
        return value
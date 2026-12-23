"""The illustrative technology in v3, section 7 (equation 9)."""

from dataclasses import dataclass
from fractions import Fraction
from math import isqrt


@dataclass(frozen=True)
class Project:
    C: int = 192
    T: int = 192
    g: Fraction = Fraction(1)
    eta: Fraction = Fraction(1)
    q: int = 2
    f: int = 3
    d: int = 6
    locked: bool = False

    def __post_init__(self):
        for key in ("C", "T", "f", "d"):
            x = getattr(self, key)
            if type(x) is not int or x < 0:
                raise ValueError(f"{key} must be a nonnegative integer")
        if type(self.q) is not int or self.q not in (0, 2, -5):
            raise ValueError("Use q=0, 2 or -5 for the three v3 validation paths")
        if not 1 <= self.C <= self.T:
            raise ValueError("Require 1 <= C <= T")
        if type(self.locked) is not bool:
            raise ValueError("locked must be a boolean")
        for key in ("g", "eta"):
            val = getattr(self, key)
            if type(val) not in (int, str, float, Fraction):
                raise ValueError(f"Invalid {key}")
            try:
                object.__setattr__(self, key, Fraction(str(val)))
            except (ValueError, ZeroDivisionError) as exc:
                raise ValueError(f"Invalid {key}") from exc
        if self.g <= 0 or not 0 <= self.eta <= 1:
            raise ValueError("Require g > 0 and 0 <= eta <= 1")

    @property
    def H(self):
        return self.T - self.C

    @property
    def depth(self):
        # Even the newest developer needs at least i units for job i.
        return (isqrt(8 * self.C + 1) - 1) // 2

    def validation(self, i):
        """Cumulative validation Q_i. The archive encodes 5i² as q=-5."""
        return 5 * i * i if self.q == -5 else self.q * i

    def work(self, m, i):
        if not 0 <= m < i:
            raise ValueError("A developer must precede its job")
        a, b = self.eta.as_integer_ratio()
        den = b + m * a
        return (b * i * i + den - 1) // den

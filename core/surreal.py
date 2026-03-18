"""Surreal number arithmetic: {L|R} representation, sign expansions, birthday."""
from __future__ import annotations
from fractions import Fraction
from functools import lru_cache


class SurrealNumber:
    """
    Surreal number in Conway's {L | R} representation.
    Internally stores a dyadic rational value for arithmetic.
    """

    def __init__(self, value: Fraction, left: list['SurrealNumber'] | None = None,
                 right: list['SurrealNumber'] | None = None):
        self.value = value
        self._left = left
        self._right = right

    # ── Named constructors ────────────────────────────────────────────────

    @classmethod
    def zero(cls) -> 'SurrealNumber':
        return cls(Fraction(0))

    @classmethod
    def from_integer(cls, n: int) -> 'SurrealNumber':
        return cls(Fraction(n))

    @classmethod
    def from_dyadic(cls, numerator: int, denominator: int) -> 'SurrealNumber':
        return cls(Fraction(numerator, denominator))

    @classmethod
    def from_sign_expansion(cls, signs: str) -> 'SurrealNumber':
        """
        Convert sign expansion (+/-) string to surreal number.
        Algorithm: start at 0, each '+' steps right, each '-' steps left in the surreal tree.
        """
        if not signs:
            return cls.zero()

        lo = None  # lower bound (None = -∞)
        hi = None  # upper bound (None = +∞)

        for ch in signs:
            # Current position is the simplest number in (lo, hi)
            cur = _simplest_in(lo, hi)
            if ch == '+':
                lo = cur
            else:
                hi = cur

        result = _simplest_in(lo, hi)
        return cls(result)

    # ── Properties ───────────────────────────────────────────────────────

    def birthday(self) -> int:
        """Day of creation in the surreal number tree."""
        v = self.value
        if v.denominator == 1:
            # Integer: birthday = |n|
            return abs(int(v))
        # Dyadic rational: birthday = log2(denominator) + |numerator / denominator rounded| ...
        # Simpler: count steps in sign expansion
        return len(self.sign_expansion())

    def sign_expansion(self) -> str:
        """Convert surreal number to sign expansion string."""
        v = self.value
        if v == 0:
            return ""

        signs = []
        lo: Fraction | None = None
        hi: Fraction | None = None

        # Walk the surreal tree to reconstruct the path
        for _ in range(64):  # max depth guard
            cur = _simplest_in(lo, hi)
            if cur == v:
                break
            if v > cur:
                signs.append('+')
                lo = cur
            else:
                signs.append('-')
                hi = cur
        else:
            return signs  # type: ignore

        return ''.join(signs)

    def left_set(self) -> list['SurrealNumber']:
        """The Left set {L | ...}."""
        signs = self.sign_expansion()
        if not signs:
            return []
        # Remove last '+' if present to get the largest left option
        results = []
        for i, ch in enumerate(signs):
            if ch == '+':
                s = SurrealNumber.from_sign_expansion(signs[:i])
                results.append(s)
        return results[-1:] if results else []

    def right_set(self) -> list['SurrealNumber']:
        """The Right set {... | R}."""
        signs = self.sign_expansion()
        if not signs:
            return []
        results = []
        for i, ch in enumerate(signs):
            if ch == '-':
                s = SurrealNumber.from_sign_expansion(signs[:i])
                results.append(s)
        return results[-1:] if results else []

    def to_display_str(self) -> str:
        """Display as {L | R} Conway notation."""
        left = self.left_set()
        right = self.right_set()
        l_str = ', '.join(str(s) for s in left) if left else ''
        r_str = ', '.join(str(s) for s in right) if right else ''
        return f"{{ {l_str} | {r_str} }}"

    def surreal_tree_path(self) -> str:
        """L/R path from root (0) to this number."""
        exp = self.sign_expansion()
        return exp.replace('+', 'R').replace('-', 'L')

    # ── Arithmetic ───────────────────────────────────────────────────────

    def __add__(self, other: 'SurrealNumber') -> 'SurrealNumber':
        return SurrealNumber(self.value + other.value)

    def __neg__(self) -> 'SurrealNumber':
        return SurrealNumber(-self.value)

    def __sub__(self, other: 'SurrealNumber') -> 'SurrealNumber':
        return SurrealNumber(self.value - other.value)

    def __lt__(self, other: 'SurrealNumber') -> bool:
        return self.value < other.value

    def __eq__(self, other: object) -> bool:
        if isinstance(other, SurrealNumber):
            return self.value == other.value
        return False

    def __le__(self, other: 'SurrealNumber') -> bool:
        return self.value <= other.value

    def __repr__(self) -> str:
        return str(self.value)

    def __str__(self) -> str:
        v = self.value
        if v.denominator == 1:
            return str(int(v))
        return f"{v.numerator}/{v.denominator}"

    # ── Surreal tree ─────────────────────────────────────────────────────

    @staticmethod
    def surreal_tree(depth: int) -> list[dict]:
        """
        All surreal numbers born by day `depth`, as a flat list with tree structure.
        Each entry: {value, sign_expansion, display, birthday, parent_sign}
        """
        nodes = [{"value": Fraction(0), "sign": "", "depth": 0, "parent": None}]
        lo_hi_pairs = [(None, None)]  # (lo, hi) for each node

        for d in range(1, depth + 1):
            new_nodes = []
            new_pairs = []
            for node, (lo, hi) in zip(nodes[:], lo_hi_pairs[:]):
                v = node["value"]
                # Left child: go left from this node
                left_lo = lo
                left_hi = v
                left_v = _simplest_in(left_lo, left_hi)
                if left_v != v and (left_lo is None or left_v > left_lo) and (left_hi is None or left_v < left_hi):
                    new_nodes.append({
                        "value": left_v,
                        "sign": node["sign"] + "-",
                        "depth": d,
                        "parent": str(v)
                    })
                    new_pairs.append((left_lo, left_hi))
                # Right child: go right
                right_lo = v
                right_hi = hi
                right_v = _simplest_in(right_lo, right_hi)
                if right_v != v and (right_lo is None or right_v > right_lo) and (right_hi is None or right_v < right_hi):
                    new_nodes.append({
                        "value": right_v,
                        "sign": node["sign"] + "+",
                        "depth": d,
                        "parent": str(v)
                    })
                    new_pairs.append((right_lo, right_hi))

            nodes.extend(new_nodes)
            lo_hi_pairs.extend(new_pairs)

        result = []
        seen = set()
        for node in nodes:
            v = node["value"]
            if v in seen:
                continue
            seen.add(v)
            s = SurrealNumber(v)
            result.append({
                "value": v,
                "display": str(s),
                "sign_expansion": node["sign"],
                "birthday": node["depth"],
                "parent": node["parent"],
            })
        return result


# ── Helpers ───────────────────────────────────────────────────────────────

def _simplest_in(lo: Fraction | None, hi: Fraction | None) -> Fraction:
    """
    Simplest surreal number strictly between lo and hi.
    'Simplest' = smallest birthday = integer if possible, else dyadic with smallest denominator.
    """
    lo_val = lo if lo is not None else Fraction(-10**9)
    hi_val = hi if hi is not None else Fraction(10**9)

    # Check for integer in range
    import math
    lo_int = math.floor(lo_val) + 1 if lo is not None else 0
    hi_int = math.ceil(hi_val) - 1 if hi is not None else 0

    # Find smallest integer strictly between lo and hi
    if lo is None and hi is None:
        return Fraction(0)
    if lo is None:
        return Fraction(math.ceil(hi_val) - 1)
    if hi is None:
        return Fraction(math.floor(lo_val) + 1)

    # Try integers first
    lo_ceil = math.ceil(float(lo_val))
    if lo_ceil > lo_val and lo_ceil < hi_val:
        return Fraction(lo_ceil)
    hi_floor = math.floor(float(hi_val))
    if hi_floor > lo_val and hi_floor < hi_val:
        return Fraction(hi_floor)

    # Try dyadic rationals with increasing denominators
    denom = 2
    while denom <= 65536:
        lo_num = math.floor(float(lo_val) * denom)
        for num in range(lo_num, math.ceil(float(hi_val) * denom) + 1):
            candidate = Fraction(num, denom)
            if candidate > lo_val and candidate < hi_val:
                return candidate
        denom *= 2

    # Fallback
    return (lo_val + hi_val) / 2

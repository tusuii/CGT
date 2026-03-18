"""Hackenbush strings: edge representation, sign expansion, surreal value."""
from __future__ import annotations
from fractions import Fraction
from core.surreal import SurrealNumber, _simplest_in


class HackenbushString:
    """
    A Hackenbush string is a chain of colored edges grounded at node 0.
    Convention: index 0 = bottom (closest to ground), last = top.
    Blue = Left = '+', Red = Right = '-'
    """

    def __init__(self, edges: str = ""):
        """
        edges: string of 'B' (blue/left) and 'R' (red/right) chars,
               from ground upward.
        """
        self.edges = edges.upper()

    def sign_expansion(self) -> str:
        """Convert B→'+', R→'-'."""
        result = ""
        for ch in self.edges:
            if ch == 'B':
                result += '+'
            elif ch == 'R':
                result += '-'
        return result

    def surreal_value(self) -> SurrealNumber:
        """
        Surreal value via sign expansion algorithm.
        B = go right (+), R = go left (-) in the surreal tree.
        """
        return SurrealNumber.from_sign_expansion(self.sign_expansion())

    def remove_edge(self, index: int) -> 'HackenbushString':
        """Remove edge at index and all edges above it (disconnected from ground)."""
        return HackenbushString(self.edges[:index])

    def toggle_edge(self, index: int) -> 'HackenbushString':
        """Toggle color of edge at index."""
        chars = list(self.edges)
        if chars[index] == 'B':
            chars[index] = 'R'
        else:
            chars[index] = 'B'
        return HackenbushString(''.join(chars))

    def add_edge(self, color: str = 'B') -> 'HackenbushString':
        """Add a new edge on top."""
        return HackenbushString(self.edges + color.upper())

    def __len__(self) -> int:
        return len(self.edges)

    def __repr__(self) -> str:
        return f"HackenbushString({self.edges!r})"


def hackenbush_sum(s1: HackenbushString, s2: HackenbushString) -> SurrealNumber:
    """Sum of two Hackenbush strings = sum of their surreal values."""
    return s1.surreal_value() + s2.surreal_value()


def outcome_from_value(value: SurrealNumber) -> str:
    """Determine game outcome from surreal value."""
    v = value.value
    if v > 0:
        return f"Left (Blue) wins by {value}"
    elif v < 0:
        from fractions import Fraction
        return f"Right (Red) wins by {SurrealNumber(-value.value)}"
    else:
        return "Second player wins (value = 0)"


# Known test cases for validation
KNOWN_VALUES = {
    "B": Fraction(1),
    "R": Fraction(-1),
    "BR": Fraction(1, 2),
    "BRR": Fraction(1, 4),
    "BBR": Fraction(3, 2),
    "RBB": Fraction(-3, 2),
    "BB": Fraction(2),
    "RR": Fraction(-2),
    "BRB": Fraction(3, 4),
}

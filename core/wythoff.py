"""Wythoff's Game: P-position calculator, Beatty sequences, golden ratio."""
import math
from fractions import Fraction

PHI = (1 + math.sqrt(5)) / 2
PHI2 = PHI * PHI  # = PHI + 1


def is_wythoff_p_position(a: int, b: int) -> bool:
    """True if (a, b) is a P-position (cold/losing position) in Wythoff's game."""
    if a > b:
        a, b = b, a
    k = b - a
    return a == int(k * PHI)


def wythoff_p_positions(max_val: int) -> list[tuple[int, int]]:
    """
    All P-positions (a_k, b_k) with a_k, b_k ≤ max_val.
    a_k = floor(k * φ),  b_k = floor(k * φ²)
    """
    positions = []
    k = 1
    while True:
        a = int(k * PHI)
        b = int(k * PHI2)
        if a > max_val and b > max_val:
            break
        if a <= max_val and b <= max_val:
            positions.append((a, b))
        k += 1
    return positions


def winning_moves_wythoff(a: int, b: int) -> list[tuple[int, int]]:
    """
    All winning moves from (a, b) if it's an N-position.
    Returns list of resulting P-positions reachable.
    """
    if is_wythoff_p_position(a, b):
        return []

    moves = []
    # Type 1: reduce one pile (like Nim)
    for new_a in range(a):
        if is_wythoff_p_position(new_a, b):
            moves.append((new_a, b))
    for new_b in range(b):
        if is_wythoff_p_position(a, new_b):
            moves.append((a, new_b))
    # Type 2: reduce both piles equally
    diff = abs(a - b)
    for d in range(1, min(a, b) + 1):
        new_a, new_b = a - d, b - d
        if is_wythoff_p_position(new_a, new_b):
            moves.append((new_a, new_b))

    # Deduplicate, keep canonical (smaller, larger)
    canonical = set()
    result = []
    for m in moves:
        c = (min(m), max(m))
        if c not in canonical:
            canonical.add(c)
            result.append(m)
    return result


def beatty_sequence(n: int, r: float) -> list[int]:
    """floor(k * r) for k = 1..n."""
    return [int(k * r) for k in range(1, n + 1)]


def phi_convergents(n: int) -> list[tuple[int, int]]:
    """
    Fibonacci fraction convergents to φ.
    Returns list of (numerator, denominator) pairs.
    """
    a, b = 1, 1
    result = [(b, a)]
    for _ in range(n - 1):
        a, b = b, a + b
        result.append((b, a))
    return result


def wythoff_grid_data(size: int) -> list[list[dict]]:
    """
    Build a size×size grid of P/N position data.
    Returns grid[row][col] = {'a': int, 'b': int, 'is_p': bool}
    """
    grid = []
    for a in range(size):
        row = []
        for b in range(size):
            row.append({
                'a': a,
                'b': b,
                'is_p': is_wythoff_p_position(a, b),
            })
        grid.append(row)
    return grid

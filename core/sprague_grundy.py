"""Sprague-Grundy engine: mex, Grundy values, Nim analysis, misère rules."""
import functools
from typing import Callable


def mex(reachable: set[int]) -> int:
    """Minimum Excludant — smallest non-negative integer not in the set."""
    i = 0
    while i in reachable:
        i += 1
    return i


@functools.lru_cache(maxsize=None)
def grundy_nim_heap(n: int) -> int:
    """Grundy value of a single Nim heap of size n equals n."""
    return n


def grundy_position(heaps: tuple[int, ...]) -> int:
    """XOR of all heap Grundy values (Sprague-Grundy theorem for Nim)."""
    result = 0
    for h in heaps:
        result ^= grundy_nim_heap(h)
    return result


def is_p_position(heaps: list[int]) -> bool:
    """XOR == 0 → P-position (current player loses with optimal opponent)."""
    return grundy_position(tuple(heaps)) == 0


def winning_move_nim(heaps: list[int]) -> tuple[int, int] | None:
    """
    Return (heap_index, remove_count) for the winning move in normal Nim.
    Returns None if already in a P-position.
    """
    xor_sum = grundy_position(tuple(heaps))
    if xor_sum == 0:
        return None
    for i, h in enumerate(heaps):
        target = h ^ xor_sum
        if target < h:
            return (i, h - target)
    return None


def is_p_position_misere(heaps: list[int]) -> bool:
    """
    Misère Nim strategy:
    - If all heaps ≤ 1: P-position iff number of heaps with 1 stone is ODD
    - Otherwise: same as normal Nim (XOR == 0 → P-position)
    """
    if all(h <= 1 for h in heaps):
        return sum(1 for h in heaps if h == 1) % 2 == 1
    return grundy_position(tuple(heaps)) == 0


def winning_move_misere(heaps: list[int]) -> tuple[int, int] | None:
    """
    Return (heap_index, remove_count) for the winning move in misère Nim.
    Returns None if current player loses.
    """
    if is_p_position_misere(heaps):
        return None

    # If all heaps ≤ 1, take last stone from a size-1 heap if odd count
    if all(h <= 1 for h in heaps):
        ones = [i for i, h in enumerate(heaps) if h == 1]
        if ones:
            return (ones[0], 1)
        return None

    # Try reducing to a misère P-position
    # Strategy: reduce so XOR=0, except if that would leave all heaps ≤ 1 with even number of 1s
    xor_sum = grundy_position(tuple(heaps))
    for i, h in enumerate(heaps):
        target = h ^ xor_sum
        if target < h:
            new_heaps = list(heaps)
            new_heaps[i] = target
            if is_p_position_misere(new_heaps):
                return (i, h - target)

    # Fallback: find any move that reaches a misère P-position
    for i, h in enumerate(heaps):
        for new_h in range(h):
            new_heaps = list(heaps)
            new_heaps[i] = new_h
            if is_p_position_misere(new_heaps):
                return (i, h - new_h)
    return None


def compute_mex_table(max_n: int = 12) -> list[dict]:
    """
    Build the MEX computation table for Nim heaps 0..max_n.
    Each row: position, reachable set, grundy value.
    """
    rows = []
    for n in range(max_n + 1):
        reachable = set(range(n))
        g = mex(reachable)
        rows.append({
            "position": n,
            "reachable": sorted(reachable),
            "grundy": g,
        })
    return rows


def xor_binary_display(heaps: list[int]) -> dict:
    """
    Return data for the binary XOR visualization.
    Shows each heap's binary, XOR column, and result.
    """
    if not heaps:
        return {"heaps": [], "xor": 0, "bits": 0}
    max_bits = max(h.bit_length() for h in heaps) if heaps else 1
    max_bits = max(max_bits, 1)
    return {
        "heaps": heaps,
        "heap_bins": [format(h, f"0{max_bits}b") for h in heaps],
        "xor": grundy_position(tuple(heaps)),
        "xor_bin": format(grundy_position(tuple(heaps)), f"0{max_bits}b"),
        "bits": max_bits,
    }

"""Combinatorial game tree: partizan games, outcome classes, game sum."""
from __future__ import annotations
from dataclasses import dataclass, field
from fractions import Fraction
from functools import lru_cache


@dataclass
class GameNode:
    """A node in a combinatorial game tree."""
    left: list['GameNode'] = field(default_factory=list)
    right: list['GameNode'] = field(default_factory=list)
    label: str = ""

    def outcome_class(self) -> str:
        """
        Four outcome classes under normal play (last move wins):
        P = second player wins (both Left and Right lose if they move first)
        N = first player wins (both Left and Right win if they move first)
        L = Left wins regardless of who moves first
        R = Right wins regardless of who moves first
        """
        l_first = self._left_wins_moving_first()
        r_first = self._right_wins_moving_first()
        if not l_first and not r_first:
            return "P"
        elif l_first and r_first:
            return "N"
        elif l_first and not r_first:
            return "L"
        else:
            return "R"

    def _left_wins_moving_first(self) -> bool:
        """Can Left win when it is Left's turn to move?"""
        if not self.left:
            return False  # Left has no moves → Left loses
        # Left wins if there exists a move m where Right then loses
        return any(not move._right_wins_moving_first() for move in self.left)

    def _right_wins_moving_first(self) -> bool:
        """Can Right win when it is Right's turn to move?"""
        if not self.right:
            return False  # Right has no moves → Right loses
        return any(not move._left_wins_moving_first() for move in self.right)

    def grundy_value(self) -> int:
        """Grundy value for impartial games (Left == Right moves)."""
        from core.sprague_grundy import mex
        reachable = set()
        for move in self.left:
            reachable.add(move.grundy_value())
        return mex(reachable)

    def to_dict(self) -> dict:
        """Serialize for display."""
        return {
            "label": self.label,
            "left": [m.to_dict() for m in self.left],
            "right": [m.to_dict() for m in self.right],
            "outcome": self.outcome_class(),
        }

    @classmethod
    def from_dict(cls, d: dict) -> 'GameNode':
        return cls(
            left=[cls.from_dict(m) for m in d.get("left", [])],
            right=[cls.from_dict(m) for m in d.get("right", [])],
            label=d.get("label", ""),
        )


# ── Preset games ──────────────────────────────────────────────────────────

def make_zero() -> GameNode:
    """0 = { | } — second player wins"""
    return GameNode(label="0")


def make_star() -> GameNode:
    """* = {0 | 0} — first player wins"""
    z = make_zero()
    return GameNode(left=[z], right=[z], label="*")


def make_star2() -> GameNode:
    """*2 = {0, * | 0, *}"""
    z = make_zero()
    s = make_star()
    return GameNode(left=[z, s], right=[z, s], label="*2")


def make_up() -> GameNode:
    """↑ = {0 | *}"""
    return GameNode(left=[make_zero()], right=[make_star()], label="↑")


def make_integer(n: int) -> GameNode:
    """Integer game n."""
    if n == 0:
        return make_zero()
    if n > 0:
        return GameNode(left=[make_integer(n - 1)], right=[], label=str(n))
    else:
        return GameNode(left=[], right=[make_integer(n + 1)], label=str(n))


def make_half() -> GameNode:
    """{0 | 1} = 1/2"""
    return GameNode(left=[make_zero()], right=[make_integer(1)], label="½")


def make_nim_heap(n: int) -> GameNode:
    """Nim heap of size n as a game tree (impartial)."""
    moves = [make_nim_heap(k) for k in range(n)]
    return GameNode(left=moves, right=moves, label=f"*{n}" if n != 1 else "*")


PRESET_GAMES = {
    "0": make_zero,
    "*": make_star,
    "*2": make_star2,
    "↑ (Up)": make_up,
    "1": lambda: make_integer(1),
    "-1": lambda: make_integer(-1),
    "2": lambda: make_integer(2),
    "½": make_half,
    "Nim heap 3": lambda: make_nim_heap(3),
    "Nim heap 4": lambda: make_nim_heap(4),
}


# ── Game sum ──────────────────────────────────────────────────────────────

def game_sum(g: GameNode, h: GameNode) -> GameNode:
    """
    G + H: parallel play on both components.
    Left can move in G or H, Right can move in G or H.
    """
    left_moves = (
        [game_sum(lg, h) for lg in g.left] +
        [game_sum(g, lh) for lh in h.left]
    )
    right_moves = (
        [game_sum(rg, h) for rg in g.right] +
        [game_sum(g, rh) for rh in h.right]
    )
    label = f"({g.label}+{h.label})" if g.label and h.label else ""
    return GameNode(left=left_moves, right=right_moves, label=label)


# ── Tree builder for visualization ────────────────────────────────────────

def collect_nodes_edges(
    node: GameNode,
    node_id: int = 0,
    parent_id: int | None = None,
    edge_label: str = "",
    max_depth: int = 4,
    depth: int = 0,
) -> tuple[list[dict], list[dict], int]:
    """
    Flatten game tree into nodes + edges for Plotly/NetworkX visualization.
    Returns (nodes, edges, next_id).
    """
    outcome = node.outcome_class()
    nodes = [{
        "id": node_id,
        "label": node.label or outcome,
        "outcome": outcome,
        "depth": depth,
    }]
    edges = []
    if parent_id is not None:
        edges.append({
            "from": parent_id,
            "to": node_id,
            "label": edge_label,
        })

    if depth >= max_depth:
        return nodes, edges, node_id + 1

    next_id = node_id + 1
    for child in node.left:
        child_nodes, child_edges, next_id = collect_nodes_edges(
            child, next_id, node_id, "L", max_depth, depth + 1
        )
        nodes.extend(child_nodes)
        edges.extend(child_edges)

    for child in node.right:
        child_nodes, child_edges, next_id = collect_nodes_edges(
            child, next_id, node_id, "R", max_depth, depth + 1
        )
        nodes.extend(child_nodes)
        edges.extend(child_edges)

    return nodes, edges, next_id

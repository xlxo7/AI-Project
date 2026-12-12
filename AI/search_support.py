"""Shared bookkeeping for Minimax and Alpha-Beta (not search decisions)."""
from dataclasses import dataclass


@dataclass
class SearchStats:
    nodes: int = 0             # Root + every recursive state visited.
    leaves: int = 0            # Terminal, cutoff-depth or actionless states.
    cutoffs: int = 0           # Bound hits (alpha >= beta); not nodes saved.

    @property
    def expanded(self):
        return self.nodes - self.leaves


def leaf_score(state, depth, ai_is_p1, heuristic, stats):
    """Count one visit. Return a leaf value, or None to expand the state."""
    stats.nodes += 1
    if state.winner is not None:
        stats.leaves += 1
        ai = state.player1 if ai_is_p1 else state.player2
        # Prefer an earlier win and a later loss, regardless of the heuristic.
        return 100_000 + depth if state.winner is ai else -100_000 - depth
    if depth <= 0:
        stats.leaves += 1
        return state.evaluate(ai_is_p1, heuristic)
    return None

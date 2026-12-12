"""Full-width, depth-limited Minimax. No pruning in this reference search."""
from AI.search_support import SearchStats, leaf_score


def minimax_search(state, depth, ai_is_p1, maximizing, heuristic, stats):
    """Return (value, action) for this node from the fixed AI's perspective."""
    value = leaf_score(state, depth, ai_is_p1, heuristic, stats)
    if value is not None:
        return value, None

    best = float('-inf') if maximizing else float('inf')
    choice = None
    for action in state.iter_legal_actions():
        child = state._child_for_legal_action(action)
        score, _ = minimax_search(child, depth - 1, ai_is_p1, not maximizing,
                                  heuristic, stats)
        if (maximizing and score > best) or (not maximizing and score < best):
            best, choice = score, action
    if choice is None:
        stats.leaves += 1
        return state.evaluate(ai_is_p1, heuristic), None
    return best, choice


def minimax(current_state, depth, is_AI_player1, is_AI_turn, heuristic='path', stats=None):
    """Numeric API retained for direct comparisons and existing callers."""
    if stats is None:
        stats = SearchStats()
    return minimax_search(current_state, depth, is_AI_player1, is_AI_turn,
                          heuristic, stats)[0]

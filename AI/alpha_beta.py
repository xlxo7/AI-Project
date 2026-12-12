"""Minimax with a bound window carried from the root to the leaves."""
from AI.search_support import SearchStats, leaf_score


def alpha_beta_search(state, depth, ai_is_p1, maximizing, alpha, beta, heuristic, stats):
    value = leaf_score(state, depth, ai_is_p1, heuristic, stats)
    if value is not None:
        return value, None

    best = float('-inf') if maximizing else float('inf')
    choice = None
    for action in state.iter_legal_actions():
        child = state._child_for_legal_action(action)
        score, _ = alpha_beta_search(child, depth - 1, ai_is_p1, not maximizing,
                                     alpha, beta, heuristic, stats)
        if maximizing:
            if score > best:
                best, choice = score, action
            alpha = max(alpha, best)
        else:
            if score < best:
                best, choice = score, action
            beta = min(beta, best)
        if alpha >= beta:
            stats.cutoffs += 1
            break
    if choice is None:
        stats.leaves += 1
        return state.evaluate(ai_is_p1, heuristic), None
    return best, choice


def alpha_beta(current_state, depth, is_AI_player1, is_AI_turn,
               alpha=float('-inf'), beta=float('inf'), heuristic='path', stats=None):
    if stats is None:
        stats = SearchStats()
    return alpha_beta_search(current_state, depth, is_AI_player1, is_AI_turn,
                             alpha, beta, heuristic, stats)[0]

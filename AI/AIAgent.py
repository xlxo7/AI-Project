"""An agent uses the same action order and leaf evaluation under either search."""
from AI.alpha_beta import alpha_beta_search
from AI.minimax import minimax_search
from AI.search_support import SearchStats
from Game.GameState import HEURISTICS


class AIAgent:
    def __init__(self, state, depth, heuristic='path', algorithm='alpha_beta'):
        if not isinstance(depth, int) or depth < 1:
            raise ValueError('Depth must be a positive number of plies')
        if heuristic not in HEURISTICS:
            raise ValueError(f'Unknown heuristic: {heuristic}')
        if algorithm not in ('minimax', 'alpha_beta'):
            raise ValueError(f'Unknown algorithm: {algorithm}')
        self.state = state
        self.depth = depth
        self.heuristic = heuristic
        self.algorithm = algorithm
        self.stats = SearchStats()
        self.last_score = None

    def get_best_action(self, is_AI_player1):
        """Choose for the side to move. The root counts as one visit."""
        if self.state.winner is None and (self.state.current_player is self.state.player1) != is_AI_player1:
            raise ValueError('Agent must play for the current player')
        self.stats = SearchStats()
        if self.algorithm == 'minimax':
            self.last_score, action = minimax_search(
                self.state, self.depth, is_AI_player1, True, self.heuristic, self.stats)
        else:
            self.last_score, action = alpha_beta_search(
                self.state, self.depth, is_AI_player1, True, float('-inf'), float('inf'),
                self.heuristic, self.stats)
        return action

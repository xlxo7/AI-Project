import unittest

from AI.AIAgent import AIAgent
from AI.alpha_beta import alpha_beta
from AI.minimax import minimax
from Game.GameState import GameState


class AITest(unittest.TestCase):

    def test_alpha_beta_and_minimax_agree_on_root_move(self):
        state = GameState()
        agent = AIAgent(state, depth=1, heuristic='path')
        action = agent.get_best_action(True)
        self.assertIsNotNone(action)

        cloned = state.clone()
        self.assertTrue(cloned.apply_action(action, verify_safety=False))
        alpha_beta_score = alpha_beta(cloned, 0, True, False, heuristic='path')
        minimax_score = minimax(cloned, 0, True, False, heuristic='path')
        self.assertEqual(alpha_beta_score, minimax_score)

    def test_all_heuristics_return_finite_scores(self):
        state = GameState()
        for heuristic in ('path', 'mobility', 'wall', 'shortest'):
            score = state.evaluate(True, heuristic)
            self.assertFalse(score != score)  # not NaN
            self.assertNotEqual(score, float('inf'))
            self.assertNotEqual(score, float('-inf'))

    def test_ai_returns_a_legal_action(self):
        for heuristic in ('path', 'mobility', 'wall', 'shortest'):
            state = GameState()
            action = AIAgent(state, depth=1, heuristic=heuristic).get_best_action(True)
            self.assertIsNotNone(action)
            self.assertIn(action[0], ('move', 'wall'))


if __name__ == '__main__':
    unittest.main()

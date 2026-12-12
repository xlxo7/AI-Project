"""Search tests exercise actual branching, not only the evaluation function."""
import unittest

from AI.AIAgent import AIAgent
from AI.alpha_beta import alpha_beta
from AI.minimax import minimax
from Game.GameState import GameState, HEURISTICS
from tests.test_wall_consistency import snapshot


class AITest(unittest.TestCase):
    def compare(self, s, depth, h):
        initial = snapshot(s)
        is_first = s.current_player is s.player1
        plain = AIAgent(s, depth, h, 'minimax')
        pruned = AIAgent(s, depth, h, 'alpha_beta')
        a, b = (agent.get_best_action(is_first) for agent in (plain, pruned))
        self.assertEqual(a, b)
        self.assertEqual(plain.last_score, pruned.last_score)
        self.assertLessEqual(pruned.stats.nodes, plain.stats.nodes)
        self.assertEqual(initial, snapshot(s))
        self.assertIn(a, s.get_legal_actions())
        self.assertTrue(s.clone().apply_action(a))
        return plain, pruned

    def test_actual_depth_two_opening(self):
        s = GameState()
        self.assertEqual(len(s.get_legal_actions()), 131)
        plain, pruned = self.compare(s, 2, 'path')
        self.assertGreater(pruned.stats.cutoffs, 0)
        self.assertLess(pruned.stats.nodes, plain.stats.nodes)

    def test_both_sides_depth_three_with_barriers_without_stock(self):
        s = GameState()
        self.assertTrue(s.place_wall((0, 3), 'h'))
        self.assertTrue(s.place_wall((6, 4), 'v'))
        s.player1.number_of_walls = s.player2.number_of_walls = 0
        for _ in range(2):
            for h in HEURISTICS:
                self.compare(s, 3, h)
            s.switch_turn()

    def test_numeric_entry_points(self):
        s = GameState()
        for h in HEURISTICS:
            self.assertEqual(minimax(s, 1, False, False, h),
                             alpha_beta(s, 1, False, False, heuristic=h))

    def test_all_heuristics_return_finite_scores_and_legal_actions(self):
        import math
        s = GameState()
        for h in HEURISTICS:
            self.assertTrue(math.isfinite(s.evaluate(True, h)))
            plain, pruned = self.compare(s, 1, h)
            self.assertEqual(plain.stats.nodes, 132)  # 131 actions + root
            self.assertEqual(pruned.stats.nodes, plain.stats.nodes)
            self.assertEqual(pruned.stats.cutoffs, 0)

    def test_tempo_breaks_tie(self):
        s = GameState()
        for h in ('path', 'mobility', 'wall'):
            self.assertEqual(s.evaluate(True, h), 0.5)
            self.assertEqual(s.evaluate(False, h), -0.5)
        s.switch_turn()
        self.assertEqual(s.evaluate(True), -0.5)
        self.assertEqual(s.evaluate(False), 0.5)

    def test_winning_jump_horizon_and_choice(self):
        s = GameState()
        s.player1.set_position((6, 3))
        s.player2.set_position((7, 3))
        for h in HEURISTICS:
            self.assertEqual(s.evaluate(True, h), 1000)
            self.assertEqual(s.evaluate(False, h), -1000)
            agent = AIAgent(s, 1, h)
            self.assertEqual(agent.get_best_action(True), ('move', (8, 3)))
            self.assertEqual(agent.last_score, 100_000)

    def test_block_opponents_immediate_win(self):
        s = GameState()
        s.player1.set_position((2, 0))
        s.player2.set_position((1, 6))
        for h in HEURISTICS:
            action = AIAgent(s, 2, h).get_best_action(True)
            self.assertIn(action, [('wall', (0, 5), 'h'), ('wall', (0, 6), 'h')])
            t = s.clone()
            self.assertTrue(t.apply_action(action))
            self.assertNotIn(('move', (0, 6)), t.get_legal_actions())

    def test_player_two_wins_and_game_over_stops_search(self):
        s = GameState()
        s.player2.set_position((1, 7))
        s.switch_turn()
        agent = AIAgent(s, 2, 'mobility')
        self.assertEqual(agent.get_best_action(False), ('move', (0, 7)))
        self.assertEqual(agent.last_score, 100_001)
        self.assertTrue(s.move_player((0, 7)))
        self.assertIsNone(agent.get_best_action(False))
        self.assertEqual(agent.stats.nodes, 1)
        self.assertEqual(minimax(s, 2, True, True), -100_002)

    def test_invalid_config_rejected(self):
        s = GameState()
        with self.assertRaises(ValueError):
            AIAgent(s, 0)
        with self.assertRaises(ValueError):
            AIAgent(s, 2, 'missing')
        with self.assertRaises(ValueError):
            AIAgent(s, 2, 'path', 'unknown')
        with self.assertRaises(ValueError):
            AIAgent(s, 2).get_best_action(False)

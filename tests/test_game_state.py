import random
import unittest

from Game.GameState import GameState


class GameStateRulesTest(unittest.TestCase):

    def test_turn_switching(self):
        state = GameState()
        self.assertEqual(state.current_player.name, 'Player 1')
        self.assertTrue(state.move_player((1, 4)))
        self.assertEqual(state.current_player.name, 'Player 2')
        self.assertTrue(state.move_player((7, 4)))
        self.assertEqual(state.current_player.name, 'Player 1')

    def test_wall_consumption_and_turn(self):
        state = GameState()
        self.assertTrue(state.place_wall((0, 0), 'h'))
        self.assertEqual(state.player1.current_number_of_walls(), 9)
        self.assertEqual(state.board.total_walls_count(), 1)
        self.assertEqual(state.current_player.name, 'Player 2')

    def test_no_trapping_rule(self):
        state = GameState()
        # Seal the blue pawn's route with an already-existing barrier.
        for col in range(9):
            state.board.add_wall((4, col), 'h')
        self.assertTrue(state._player_trapped(state.player1))
        # Adding an unrelated wall must still be rejected because one pawn
        # has no path to the goal.
        self.assertFalse(state.place_wall((0, 0), 'h'))

    def test_winner_detection(self):
        state = GameState()
        state.player1.set_position((7, 4))
        state.player2.set_position((8, 3))
        self.assertFalse(state.player1.has_won)
        self.assertTrue(state.move_player((8, 4)))
        self.assertTrue(state.player1.has_won)
        self.assertEqual(state.winner.name, 'Player 1')

    def test_advertised_wall_actions_are_legal(self):
        state = GameState()
        for action in [a for a in state.get_legal_actions() if a[0] == 'wall'][:30]:
            clone = state.clone()
            self.assertTrue(clone.apply_action(action), action)


class NoTrappingConsistencyTest(unittest.TestCase):

    def test_advertised_walls_match_bruteforce(self):
        rng = random.Random(1234)
        for _ in range(8):
            state = GameState()
            for _ in range(rng.randint(1, 10)):
                actions = state.get_legal_actions()
                walls = [a for a in actions if a[0] == 'wall']
                moves = [a for a in actions if a[0] == 'move']
                if walls and rng.random() < 0.6:
                    state.apply_action(rng.choice(walls))
                else:
                    state.apply_action(rng.choice(moves))

            advertised = {a for a in state.get_legal_actions() if a[0] == 'wall'}
            brute_force = set()
            for row in range(8):
                for col in range(8):
                    for orientation in ('v', 'h'):
                        clone = state.clone()
                        if clone.place_wall((row, col), orientation):
                            brute_force.add(('wall', (row, col), orientation))
            self.assertEqual(advertised, brute_force)


if __name__ == '__main__':
    unittest.main()


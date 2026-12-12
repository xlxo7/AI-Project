"""The mouse uses the full placement rule, never an automatic fallback move."""
import os
import unittest

os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')
os.environ.setdefault('PYGAME_HIDE_SUPPORT_PROMPT', '1')

from constants import (ILLEGAL_WALL_COLOR, LEGAL_WALL_COLOR, OFFSET_X, OFFSET_Y,
                       SQUARE_SIZE as S)
from Game.GameState import GameState
from main import handle_board_click, initialize_game, wall_preview
from tests.test_wall_consistency import snapshot
from utils_functions import center, pixels_to_cells


class InputTest(unittest.TestCase):
    def test_failed_wall_is_not_a_pawn_move(self):
        s = GameState()
        s.place_wall((1, 4), 'h')
        s.move_player((7, 4))
        # The top part of the forbidden wall's click target lies in a reachable cell.
        point = (OFFSET_X + 4*S + 20, OFFSET_Y + 2*S - 2)
        self.assertEqual(pixels_to_cells(point), (1, 4))
        self.assertTrue(s.board.is_move_legal((0, 4), (1, 4), (7, 4)))
        before = snapshot(s)
        self.assertEqual(wall_preview(s, point, 'h'), ((1, 4), ILLEGAL_WALL_COLOR))
        self.assertFalse(handle_board_click(s, point, 'h'))
        self.assertEqual(before, snapshot(s))
        self.assertTrue(handle_board_click(s, center((1, 4)), 'h'))
        self.assertIs(s.current_player, s.player2)

    def test_preview_rejects_trap(self):
        s = GameState()
        s.place_wall((0, 2), 'v')
        s.place_wall((0, 4), 'v')
        point = (OFFSET_X + 3*S + 20, OFFSET_Y + S)
        before = snapshot(s)
        self.assertEqual(wall_preview(s, point, 'h'), ((0, 3), ILLEGAL_WALL_COLOR))
        self.assertFalse(handle_board_click(s, point, 'h'))
        self.assertEqual(snapshot(s), before)

    def test_vertical_wall_accepted_and_debited_once(self):
        s = GameState()
        point = (OFFSET_X + 3*S, OFFSET_Y + S + 10)
        self.assertEqual(wall_preview(s, point, 'v'), ((1, 2), LEGAL_WALL_COLOR))
        self.assertTrue(handle_board_click(s, point, 'v'))
        self.assertEqual(s.board.v_walls, {(1, 2)})
        self.assertEqual(s.player1.number_of_walls, 9)
        self.assertIs(s.current_player, s.player2)

    def test_no_stock_and_outside_click(self):
        s = GameState()
        s.player1.number_of_walls = 0
        before = snapshot(s)
        point = (OFFSET_X + 5*S, OFFSET_Y + 4*S + 20)
        self.assertEqual(wall_preview(s, point, 'v')[1], ILLEGAL_WALL_COLOR)
        self.assertFalse(handle_board_click(s, point, 'v'))
        self.assertFalse(handle_board_click(s, (1, 1), 'h'))
        self.assertEqual(snapshot(s), before)

    def test_names_sides_and_human_starts(self):
        for color in ('blue', 'red'):
            config = dict(mode='ai', selected_color=color, player1_name='Human',
                          player2_name='Computer')
            s, human, cpu, agent, orientation = initialize_game(config, 2, 'wall')
            self.assertIs(s.current_player, human)
            self.assertIs(s.next_player, cpu)
            self.assertEqual(human.name, 'Human')
            self.assertEqual(cpu.name, 'Computer')
            self.assertEqual(agent.heuristic, 'wall')
            self.assertEqual(orientation, 'h')

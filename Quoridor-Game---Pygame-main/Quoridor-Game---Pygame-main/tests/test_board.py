import unittest

from Game.Board import Board
from utils_functions import get_straight_jumping_position


class BoardGeometryTest(unittest.TestCase):

    def test_horizontal_wall_blocks_two_vertical_edges(self):
        board = Board()
        board.add_wall((0, 0), 'h')

        self.assertFalse(board.is_move_legal((0, 0), (1, 0), (8, 4)))
        self.assertFalse(board.is_move_legal((0, 1), (1, 1), (8, 4)))
        self.assertTrue(board.is_move_legal((1, 0), (2, 0), (8, 4)))
        self.assertTrue(board.is_move_legal((0, 0), (0, 1), (8, 4)))

    def test_vertical_wall_blocks_two_horizontal_edges(self):
        board = Board()
        board.add_wall((0, 0), 'v')

        self.assertFalse(board.is_move_legal((0, 0), (0, 1), (8, 4)))
        self.assertFalse(board.is_move_legal((1, 0), (1, 1), (8, 4)))
        self.assertTrue(board.is_move_legal((0, 0), (1, 0), (8, 4)))
        self.assertTrue(board.is_move_legal((0, 1), (0, 2), (8, 4)))

    def test_walls_cannot_overlap_or_cross(self):
        board = Board()
        board.add_wall((2, 3), 'h')

        self.assertFalse(board.is_wall_legal((2, 3), 'h'))
        self.assertFalse(board.is_wall_legal((2, 2), 'h'))
        self.assertFalse(board.is_wall_legal((2, 4), 'h'))
        self.assertFalse(board.is_wall_legal((2, 3), 'v'))

    def test_wall_on_boundary_is_illegal(self):
        board = Board()
        self.assertFalse(board.is_wall_legal((8, 0), 'h'))
        self.assertFalse(board.is_wall_legal((0, 8), 'v'))

    def test_jump_requires_free_landing_square(self):
        board = Board()
        board.add_wall((1, 4), 'h')
        moves = board.get_legal_moves((0, 4), (1, 4))
        self.assertNotIn((2, 4), moves)

    def test_no_jump_through_wall_between_pawns(self):
        board = Board()
        board.add_wall((0, 4), 'h')
        moves = board.get_legal_moves((0, 4), (1, 4))
        self.assertNotIn((2, 4), moves)


if __name__ == '__main__':
    unittest.main()

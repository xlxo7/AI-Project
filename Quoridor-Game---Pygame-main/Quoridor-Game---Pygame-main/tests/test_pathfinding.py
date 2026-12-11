import unittest

from Game.Board import Board
from Game.pathfinding import shortest_path, shortest_path_cells


class PathfindingTest(unittest.TestCase):

    def test_straight_path(self):
        board = Board()
        self.assertEqual(shortest_path(board, (0, 4), 8), 8)
        path = shortest_path_cells(board, (0, 4), 8)
        self.assertEqual(len(path), 9)
        self.assertEqual(path[0], (0, 4))
        self.assertEqual(path[-1], (8, 4))

    def test_wall_blocks_path(self):
        board = Board()
        board.add_wall((3, 4), 'h')
        self.assertEqual(shortest_path(board, (0, 4), 8), 9)
        path = shortest_path_cells(board, (0, 4), 8)
        self.assertEqual(len(path), 10)
        self.assertEqual(path[-1][0], 8)

    def test_unreachable_goal_returns_none(self):
        board = Board()
        for col in range(9):
            board.add_wall((4, col), 'h')
        self.assertIsNone(shortest_path(board, (0, 4), 8))


if __name__ == '__main__':
    unittest.main()

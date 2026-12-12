"""Regressions: a drawn wall, BFS and actual pawn movement must agree."""
import unittest
from collections import deque

from Game.Board import Board
from Game.GameState import GameState
from Game.pathfinding import shortest_path, shortest_path_cells


def snapshot(s):
    return (s.current_player.name, s.next_player.name, s.winner,
            s.player1.position, s.player2.position,
            s.player1.number_of_walls, s.player2.number_of_walls,
            frozenset(s.board.h_walls), frozenset(s.board.v_walls))


def reference_edges(board):
    """Independent grid oracle: explicitly erase two undirected links per wall."""
    cells = {(r, c) for r in range(9) for c in range(9)}
    graph = {(r, c): {(r-1, c), (r+1, c), (r, c-1), (r, c+1)} & cells
             for r, c in cells}
    def remove(a, b):
        graph[a].discard(b)
        graph[b].discard(a)
    for r, c in board.h_walls:
        for j in (c, c + 1):
            remove((r, j), (r + 1, j))
    for r, c in board.v_walls:
        for i in (r, r + 1):
            remove((i, c), (i, c + 1))
    return graph


def reference_distance(graph, start, row):
    queue = deque([(start, 0)])
    seen = {start}
    while queue:
        cell, distance = queue.popleft()
        if cell[0] == row:
            return distance
        for other in graph[cell] - seen:
            seen.add(other)
            queue.append((other, distance + 1))
    return None


class WallConsistency(unittest.TestCase):
    def test_second_half_changes_distance(self):
        b = Board()
        b.add_wall((0, 3), 'h')
        self.assertNotIn((1, 4), b.get_legal_moves((0, 4), (8, 4)))
        self.assertEqual(shortest_path(b, (0, 4), 8), 9)
        self.assertNotIn((1, 4), b.get_neighbors((0, 4)))
        self.assertNotIn((0, 4), b.get_neighbors((1, 4)))
        self.assertEqual(len(shortest_path_cells(b, (0, 4), 8)), 10)
        b.remove_wall((0, 3), 'h')
        self.assertEqual(shortest_path(b, (0, 4), 8), 8)

    def test_all_128_single_wall_layouts(self):
        for r in range(8):
            for c in range(8):
                for direction in 'hv':
                    b = Board()
                    b.add_wall((r, c), direction)
                    expected = reference_edges(b)
                    for cell, next_cells in expected.items():
                        case = (r, c, direction, cell)
                        self.assertEqual(set(b.get_neighbors(cell)), next_cells, case)
                        # No other pawn on this edge: no jumps to consider.
                        self.assertEqual(set(b.get_legal_moves(cell, None)), next_cells, case)
                    for start, end in [((0, 4), 8), ((8, 4), 0)]:
                        self.assertEqual(shortest_path(b, start, end),
                                         reference_distance(expected, start, end))

    def test_last_exit_at_either_starting_row(self):
        for r in (0, 7):
            with self.subTest(row=r):
                s = GameState()
                self.assertTrue(s.place_wall((r, 2), 'v'))
                self.assertTrue(s.place_wall((r, 4), 'v'))
                close = ('wall', (r, 3), 'h')
                before = snapshot(s)
                self.assertTrue(s.board.is_wall_legal(*close[1:]))
                self.assertNotIn(close, s.get_legal_actions())
                self.assertFalse(s.apply_action(close))
                self.assertEqual(snapshot(s), before)
                self.assertTrue(s.place_wall((r, 5), 'h'))  # harmless alternative

    def test_vertical_wall_cannot_close_last_exit(self):
        for col in (0, 7):
            s = GameState()
            s.player1.set_position((4, 0 if col == 0 else 8))
            self.assertTrue(s.place_wall((2, col), 'h'))
            self.assertTrue(s.place_wall((4, col), 'h'))
            before = snapshot(s)
            self.assertNotIn(('wall', (3, col), 'v'), s.get_legal_actions())
            self.assertFalse(s.place_wall((3, col), 'v'))
            self.assertEqual(snapshot(s), before)

    def test_bounds_and_invalid_directions(self):
        s = GameState()
        for p in ((-1, 2), (3, -1), (8, 6), (3, 8)):
            for d in 'hv':
                self.assertFalse(s.board.is_wall_legal(p, d))
                self.assertFalse(s.place_wall(p, d))
        self.assertFalse(s.place_wall((3, 3), 'bad'))
        self.assertEqual(snapshot(s), snapshot(GameState()))

    def test_no_walls_means_moves_only(self):
        s = GameState()
        s.player1.number_of_walls = 0
        self.assertEqual({a[0] for a in s.get_legal_actions()}, {'move'})
        self.assertFalse(s.place_wall((3, 3), 'v'))

    def test_finish_is_final(self):
        s = GameState()
        s.player1.set_position((7, 3))
        self.assertTrue(s.move_player((8, 3)))
        before = snapshot(s)
        self.assertEqual(s.get_legal_actions(), [])
        self.assertFalse(s.move_player((7, 3)))
        self.assertFalse(s.place_wall((4, 3), 'h'))
        self.assertEqual(snapshot(s), before)

    def test_straight_jump_and_both_sidesteps(self):
        b = Board()
        self.assertEqual(set(b.get_legal_moves((3, 4), (4, 4))),
                         {(2, 4), (5, 4), (3, 3), (3, 5)})
        b.add_wall((4, 3), 'h')
        self.assertEqual(set(b.get_legal_moves((3, 4), (4, 4))),
                         {(2, 4), (4, 3), (4, 5), (3, 3), (3, 5)})
        b.add_wall((4, 4), 'v')
        self.assertNotIn((4, 5), b.get_legal_moves((3, 4), (4, 4)))

    def test_independent_clone(self):
        live = GameState()
        before = snapshot(live)
        other = live.clone()
        self.assertTrue(other.place_wall((0, 3), 'h'))
        self.assertTrue(other.move_player((7, 4)))
        self.assertEqual(snapshot(live), before)
        self.assertEqual(shortest_path(live.board, (0, 4), 8), 8)
        self.assertEqual(shortest_path(other.board, (0, 4), 8), 9)


class MultiWallAgreements(unittest.TestCase):
    def test_grid_and_all_legal_walls_against_independent_oracle(self):
        import random
        rng = random.Random(361310)
        for count in (0, 2, 5, 7, 10, 13, 16, 19):
            s = GameState()
            for _ in range(count):
                # Alternate real placements. Occasionally advance to a new cell.
                if rng.randrange(3) == 0:
                    moves = [a for a in s.get_legal_actions() if a[0] == 'move']
                    self.assertTrue(s.apply_action(rng.choice(moves)))
                walls = [a for a in s.get_legal_actions() if a[0] == 'wall']
                if not walls:
                    break
                self.assertTrue(s.apply_action(rng.choice(walls)))
            before = snapshot(s)
            geom = reference_edges(s.board)
            self.assertEqual(geom, {c: set(s.board.get_neighbors(c)) for c in geom})
            for p in (s.player1, s.player2):
                self.assertEqual(shortest_path(s.board, p.position, p.goal_row),
                                 reference_distance(geom, p.position, p.goal_row))
            advertised = set(s.get_legal_actions())
            for r in range(8):
                for c in range(8):
                    for axis in 'hv':
                        candidate = ('wall', (r, c), axis)
                        allowed = (s.current_player.number_of_walls > 0
                                   and s.board.is_wall_legal((r, c), axis))
                        if allowed:
                            trial = s.board.clone()
                            trial.add_wall((r, c), axis)
                            g = reference_edges(trial)
                            allowed = all(reference_distance(g, p.position, p.goal_row)
                                          is not None for p in (s.player1, s.player2))
                        self.assertEqual(candidate in advertised, allowed, candidate)
                        self.assertEqual(s.can_place_wall((r, c), axis), allowed, candidate)
            self.assertEqual(snapshot(s), before)

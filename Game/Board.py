"""Quoridor geometry. One graph is shared by movement and pathfinding."""
from constants import GRID_COL, GRID_ROW, TOTAL_WALLS
from utils_functions import (get_orthogonal_positions, get_straight_jumping_position,
                             is_inside_board)


# Tuples are immutable. A clone can safely share the unchanged tuples, even
# when a candidate move changes its own copy of the adjacency dictionary.
_OPEN = {(r, c): tuple(n for n in get_orthogonal_positions((r, c))
                       if is_inside_board(n))
         for r in range(GRID_ROW) for c in range(GRID_COL)}


def wall_edges(position, orientation):
    """The two undirected edges of a wall, each ordered top/left first."""
    r, c = position
    if orientation == 'h':
        return (((r, c), (r + 1, c)), ((r, c + 1), (r + 1, c + 1)))
    if orientation == 'v':
        return (((r, c), (r, c + 1)), ((r + 1, c), (r + 1, c + 1)))
    raise ValueError('Wall orientation must be h or v')


WALL_LINKS = {((r, c), axis): wall_edges((r, c), axis)
              for r in range(GRID_ROW - 1) for c in range(GRID_COL - 1)
              for axis in ('v', 'h')}


class Board:
    def __init__(self):
        self.h_walls = set()
        self.v_walls = set()
        self._neighbors = _OPEN.copy()

    def clone(self):
        other = Board.__new__(Board)
        other.h_walls = self.h_walls.copy()
        other.v_walls = self.v_walls.copy()
        other._neighbors = self._neighbors.copy()
        return other

    def total_walls_count(self):
        return len(self.v_walls) + len(self.h_walls)

    def is_wall_legal(self, position, orientation):
        """Geometry only. Use GameState.can_place_wall for the full rules."""
        if self.total_walls_count() >= TOTAL_WALLS:
            return False
        if (position, orientation) not in WALL_LINKS:  # Includes negative coordinates.
            return False
        if position in self.h_walls or position in self.v_walls:
            return False  # Crossing an existing wall, or the same anchor twice.
        r, c = position
        if orientation == 'h':
            return (r, c - 1) not in self.h_walls and (r, c + 1) not in self.h_walls
        return (r - 1, c) not in self.v_walls and (r + 1, c) not in self.v_walls

    def add_wall(self, position, orientation):
        """Low-level edit, not a turn. GameState checks placement before use."""
        edges = WALL_LINKS.get((position, orientation))
        if edges is None:
            return False
        walls = self.h_walls if orientation == 'h' else self.v_walls
        walls.add(position)
        for a, b in edges:
            self._neighbors[a] = tuple(n for n in self._neighbors[a] if n != b)
            self._neighbors[b] = tuple(n for n in self._neighbors[b] if n != a)
        return True

    def remove_wall(self, position, orientation):
        """Undo a placement without changing the order of BFS tie breaks."""
        edges = WALL_LINKS.get((position, orientation))
        walls = self.h_walls if orientation == 'h' else self.v_walls
        if edges is None or position not in walls:
            return False
        walls.remove(position)
        # A legal wall cannot overlap another. Restore just these two links.
        for a, b in edges:
            self._neighbors[a] = tuple(n for n in _OPEN[a] if n == b or n in self._neighbors[a])
            self._neighbors[b] = tuple(n for n in _OPEN[b] if n == a or n in self._neighbors[b])
        return True

    def has_wall_in_between(self, current_position, new_position):
        return (new_position in _OPEN[current_position]
                and new_position not in self._neighbors[current_position])

    def get_neighbors(self, position):
        """Open orthogonal passages, ignoring the temporarily occupied square."""
        return self._neighbors[position]

    def get_legal_moves(self, current_position, opponent_position):
        moves = []
        for position in self.get_neighbors(current_position):
            if position != opponent_position:
                moves.append(position)
                continue
            # Reaching this branch means the two pawns are adjacent and there
            # is no wall between them. Jump straight if the landing is open.
            landing = get_straight_jumping_position(current_position, position)
            beyond = self.get_neighbors(position)
            if landing in beyond:
                moves.append(landing)
            else:
                # A wall or the board edge blocks the jump. The remaining
                # open neighbours, excluding our origin, are the sidesteps.
                moves.extend(p for p in beyond if p != current_position)
        return moves

    def is_move_legal(self, current_position, new_position, opponent_position):
        return new_position in self.get_legal_moves(current_position, opponent_position)

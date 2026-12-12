from constants import *
from utils_functions import *


class Board:
    
    def __init__(self):
        self.h_walls = set()
        self.v_walls = set()
        self._neighbors = self._build_neighbor_table()
    
    def _build_neighbor_table(self):
        # For each cell store (neighbor, horizontal_wall_coordinate,
        # vertical_wall_coordinate). Exactly one of the two wall coordinates
        # is relevant for a given neighbor; None means the edge is not blocked
        # by that wall orientation.
        table = {}
        for row in range(GRID_ROW):
            for col in range(GRID_COL):
                entries = []
                if row + 1 < GRID_ROW:
                    entries.append(((row + 1, col), (row, col), None))
                if row - 1 >= 0:
                    entries.append(((row - 1, col), (row - 1, col), None))
                if col + 1 < GRID_COL:
                    entries.append(((row, col + 1), None, (row, col)))
                if col - 1 >= 0:
                    entries.append(((row, col - 1), None, (row, col - 1)))
                table[(row, col)] = entries
        return table
    
    def total_walls_count(self):
        return len(self.v_walls) + len(self.h_walls)
    
    def add_wall(self, position, orientation):
        if orientation == 'h':
            self.h_walls.add(position)
        elif orientation == 'v':
            self.v_walls.add(position)
            
            
    def is_wall_legal(self, position, orientation):
        # Check count of walls
        if self.total_walls_count() >= TOTAL_WALLS:
            return False
        
        # Check boundaries
        if position is None or orientation not in ('v', 'h'):
            return False
        
        row, col = position
        is_out_of_bounds = col >= GRID_COL - 1 or row >= GRID_ROW - 1
        if is_out_of_bounds: return False
        
        # Check overlapping = add another wall on a place has already wall
        v_non_allowd_positions = [(row - 1, col), (row, col) ,(row + 1, col)]
        h_non_allowd_positions = [(row, col - 1), (row, col) ,(row, col + 1)]
        
        if orientation == 'h':
            for pos in h_non_allowd_positions:
                if pos in self.h_walls:
                    return False
        elif orientation == 'v':
            for pos in v_non_allowd_positions:
                if pos in self.v_walls:
                    return False
        
        # Check crossing
        if orientation == 'h':
            if position in self.v_walls:
                return False

        elif orientation == 'v':
            if position in self.h_walls:
                return False
            
        return True
    
    def remove_wall(self, position, orientation):
        if orientation == 'h':
            self.h_walls.discard(position)

        elif orientation == 'v':
            self.v_walls.discard(position)
        
        
    def _horizontal_edge_blocked(self, row, col):
        # A horizontal wall at (r, c) spans two cell widths, so it blocks the
        # edge under (r, c) and the edge under (r, c + 1).
        return (row, col) in self.h_walls or (row, col - 1) in self.h_walls

    def _vertical_edge_blocked(self, row, col):
        # A vertical wall at (r, c) spans two cell heights, so it blocks the
        # edge right of (r, c) and the edge right of (r + 1, c).
        return (row, col) in self.v_walls or (row - 1, col) in self.v_walls

    def has_wall_in_between(self, current_position, new_position):
        c_row, c_col = current_position
        n_row, n_col = new_position

        if n_row != c_row:
            wall_row = min(n_row, c_row)
            return self._horizontal_edge_blocked(wall_row, c_col)

        if n_col != c_col:
            wall_col = min(n_col, c_col)
            return self._vertical_edge_blocked(c_row, wall_col)

        return False
    
    def get_legal_moves(self, current_position, opponent_position):
        moves = []
        
        for position in get_orthogonal_positions(current_position):

            if not is_inside_board(position) or self.has_wall_in_between(current_position, position):
                continue
            
            
            if position == opponent_position:
                # Jumping over the opponent is only possible when there is no
                # wall between the two pawns and the landing square is free.
                if not self.has_wall_in_between(current_position, opponent_position):
                    jumping_position = get_straight_jumping_position(
                        current_position, opponent_position
                    )

                    if (is_inside_board(jumping_position) and not self.has_wall_in_between(opponent_position, jumping_position)):
                        moves.append(jumping_position)
                        continue

                o_row, o_col = opponent_position

                if current_position[0] == opponent_position[0]:
                    diagonal_positions = [
                        (o_row + 1, o_col),
                        (o_row - 1, o_col)
                    ]
                else:
                    diagonal_positions = [
                        (o_row, o_col + 1),
                        (o_row, o_col - 1)
                    ]

                for diagonal in diagonal_positions:
                    if not is_inside_board(diagonal) or diagonal == current_position or self.has_wall_in_between(opponent_position, diagonal):
                        continue

                    moves.append(diagonal)
                continue
            moves.append(position)
        return moves
        
    def is_move_legal(self, current_position, new_position, opponent_position):
        return new_position in self.get_legal_moves(current_position, opponent_position)
    
    def get_neighbors(self, position):
        neighbors = []

        for neighbor, h_wall, v_wall in self._neighbors[position]:
            if h_wall in self.h_walls or v_wall in self.v_walls:
                continue
            neighbors.append(neighbor)
        return neighbors

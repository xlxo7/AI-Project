from Game.Board import Board
from Game.Player import Player
from Game.pathfinding import shortest_path, shortest_path_cells
from constants import *
from copy import copy


class GameState:
    def __init__(self, player1_name = "Player 1", player2_name = "Player 2", vs_ai = False, human_color = "blue"):
        self.board = Board()
        if vs_ai and human_color == "red":
            player1_name, player2_name = player2_name, player1_name
        
        player1_position = (0, GRID_COL // 2)
        player2_position = (GRID_ROW - 1, GRID_COL // 2)

        self.player1 = Player(player1_name, player1_position, PLAYER1_COLOR, GRID_ROW - 1)
        self.player2 = Player(player2_name, player2_position, PLAYER2_COLOR, 0)

        self.current_player = self.player1
        self.next_player = self.player2

        self.winner = None

        self.vs_ai = vs_ai
    
    def switch_turn(self):
        self.current_player, self.next_player = self.next_player, self.current_player
    
    def move_player(self, new_position):
        current_player = self.current_player
        next_player = self.next_player
        
        if self.board.is_move_legal(current_player.get_position(), new_position, next_player.get_position()):
            current_player.set_position(new_position)

            if current_player.has_won:
                self.winner = current_player
                return True
        
            self.switch_turn()
            return True
        
        return False
        
    def place_wall(self, position, orientation, verify_safety=True):
        current_player = self.current_player
        next_player = self.next_player
        
        if current_player.current_number_of_walls() <= 0 or not self.board.is_wall_legal(position, orientation):
            return False
        
        self.board.add_wall(position, orientation)

        # No-trapping rule: both pawns must still have a path to their goal.
        # Actions returned by get_legal_actions() have already passed this
        # check, so the search can skip the redundant verification.
        if verify_safety and (self._player_trapped(current_player) or self._player_trapped(next_player)):
            self.board.remove_wall(position, orientation)
            return False
        
        current_player.add_wall()
        self.switch_turn()
        return True
    
    def get_legal_actions(self):
        legal_actions = []
        
        # Moves
        legal_moves = self.board.get_legal_moves(
            self.current_player.get_position(),
            self.next_player.get_position()
        )
        for legal_move in legal_moves:
            legal_actions.append(("move", legal_move))
        
        # Walls
        current_player = self.current_player
        next_player = self.next_player

        if current_player.current_number_of_walls() <= 0:
            return legal_actions
        if self.board.total_walls_count() >= TOTAL_WALLS:
            return legal_actions

        # For every candidate wall, first check whether either pawn's current
        # shortest path crosses that wall. A wall can only disconnect a pawn
        # when it is used by every path to the goal; in particular, if the
        # current shortest path does not use the edge, that path survives.
        current_path = shortest_path_cells(
            self.board, current_player.get_position(), current_player.goal_row
        )
        next_path = shortest_path_cells(
            self.board, next_player.get_position(), next_player.goal_row
        )
        if current_path is None or next_path is None:
            # A player is already cut off; do not add more walls.
            return legal_actions

        current_edges = self._path_edges(current_path)
        next_edges = self._path_edges(next_path)

        blocking_actions = []
        other_actions = []

        for row in range(GRID_ROW - 1):
            for col in range(GRID_COL - 1):
                for orientation in ('v', 'h'):
                    position = (row, col)

                    if not self.board.is_wall_legal(position, orientation):
                        continue

                    edges = self._wall_edges(position, orientation)
                    hits_current = bool(edges & current_edges)
                    hits_next = bool(edges & next_edges)

                    if hits_current and self._wall_traps_player(current_player, position, orientation):
                        continue
                    if hits_next and self._wall_traps_player(next_player, position, orientation):
                        continue

                    if hits_next:
                        # Walls that cut off the opponent's current route are
                        # promising moves; trying them first tightens the
                        # alpha-beta window.
                        blocking_actions.append(("wall", position, orientation))
                    else:
                        other_actions.append(("wall", position, orientation))

        legal_actions.extend(blocking_actions)
        legal_actions.extend(other_actions)

        return legal_actions
    
    def clone(self):
        cloned_state = GameState.__new__(GameState)
        cloned_state.board = Board()
        cloned_state.board.h_walls = set(self.board.h_walls)
        cloned_state.board.v_walls = set(self.board.v_walls)
        cloned_state.player1 = copy(self.player1)
        cloned_state.player2 = copy(self.player2)

        if self.current_player is self.player1:
            cloned_state.current_player = cloned_state.player1
            cloned_state.next_player = cloned_state.player2
        else:
            cloned_state.current_player = cloned_state.player2
            cloned_state.next_player = cloned_state.player1

        if self.winner is self.player1:
            cloned_state.winner = cloned_state.player1
        elif self.winner is self.player2:
            cloned_state.winner = cloned_state.player2
        else:
            cloned_state.winner = None

        cloned_state.vs_ai = self.vs_ai
        return cloned_state
    
    def apply_action(self, action, verify_safety=True):
        action_type = action[0]
        
        if action_type == "move": 
            return self.move_player(action[1])
            
        elif action_type == "wall":
            return self.place_wall(action[1], action[2], verify_safety=verify_safety)
        
        return False
    
    def evaluate(self, is_AI_player1, heuristic="path"):
        # Instead of AI as an object, we fix it as a fixed player
        # instead of receiving it from previous states
        opponent = (
            self.player2 if is_AI_player1 else self.player1
        )
        AI_player = (
            self.player1 if is_AI_player1 else self.player2
        )

        if opponent.has_won:
            return float("-inf")
        if AI_player.has_won:
            return float("inf")
        
        AI_distance = shortest_path(self.board, AI_player.get_position(), AI_player.goal_row)
        opponent_distance = shortest_path(self.board, opponent.get_position(), opponent.goal_row)
        
        if AI_distance is None:
            return float("-inf")
        if opponent_distance is None:
            return float("inf")
        
        distance_score = opponent_distance - AI_distance
        wall_score = AI_player.current_number_of_walls() - opponent.current_number_of_walls()

        if heuristic == "path":
            # Path advantage plus a small bonus for keeping wall resources.
            return distance_score + 0.05 * wall_score

        if heuristic == "mobility":
            # Path advantage plus a tempo term based on the number of legal
            # pawn moves available to each side.
            ai_mobility = len(self.board.get_legal_moves(
                AI_player.get_position(), opponent.get_position()
            ))
            opponent_mobility = len(self.board.get_legal_moves(
                opponent.get_position(), AI_player.get_position()
            ))
            return distance_score + 0.05 * wall_score + 0.25 * (ai_mobility - opponent_mobility)

        if heuristic == "wall":
            # Same path term with a stronger weight on wall resources.
            return distance_score + 0.15 * wall_score

        if heuristic == "shortest":
            # Pure shortest-path mode used by the interactive game: the pawn
            # follows the route that minimises its own distance, with the
            # opponent's distance only as a tiny tie-breaker.
            return -AI_distance + 0.001 * opponent_distance

        raise ValueError(f"Unknown heuristic: {heuristic}")

    @staticmethod
    def _path_edges(path):
        if path is None:
            return set()
        return {frozenset((path[index], path[index + 1])) for index in range(len(path) - 1)}

    @staticmethod
    def _wall_edges(position, orientation):
        """Both cell edges sealed by a wall (a wall spans two cell widths)."""
        row, col = position
        if orientation == 'h':
            return {
                frozenset(((row, col), (row + 1, col))),
                frozenset(((row, col + 1), (row + 1, col + 1))),
            }
        return {
            frozenset(((row, col), (row, col + 1))),
            frozenset(((row + 1, col), (row + 1, col + 1))),
        }

    def _player_trapped(self, player):
        return shortest_path(self.board, player.get_position(), player.goal_row) is None

    def _wall_traps_player(self, player, position, orientation):
        self.board.add_wall(position, orientation)
        trapped = self._player_trapped(player)
        self.board.remove_wall(position, orientation)
        return trapped

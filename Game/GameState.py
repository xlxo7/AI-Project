"""Turns, victory, legal wall generation and evaluation."""
from copy import copy

from constants import GRID_COL, GRID_ROW, PLAYER1_COLOR, PLAYER2_COLOR, TOTAL_WALLS
from Game.Board import Board, WALL_LINKS
from Game.Player import Player
from Game.pathfinding import shortest_path, shortest_path_cells


HEURISTICS = ('path', 'mobility', 'wall', 'shortest')


class GameState:
    def __init__(self, player1_name='Player 1', player2_name='Player 2',
                 vs_ai=False, human_color='blue'):
        self.board = Board()
        if vs_ai and human_color == 'red':
            player1_name, player2_name = player2_name, player1_name
        self.player1 = Player(player1_name, (0, GRID_COL // 2), PLAYER1_COLOR, GRID_ROW - 1)
        self.player2 = Player(player2_name, (GRID_ROW - 1, GRID_COL // 2), PLAYER2_COLOR, 0)
        self.current_player, self.next_player = self.player1, self.player2
        self.winner = None
        self.vs_ai = vs_ai

    def switch_turn(self):
        self.current_player, self.next_player = self.next_player, self.current_player

    def move_player(self, new_position):
        player = self.current_player
        if self.winner is not None or not self.board.is_move_legal(
                player.position, new_position, self.next_player.position):
            return False
        player.set_position(new_position)
        if player.has_won:
            self.winner = player
        else:
            self.switch_turn()
        return True

    def _player_trapped(self, player):
        return shortest_path(self.board, player.position, player.goal_row) is None

    def _paths_survive(self, position, orientation, players):
        """Simulate on a separate graph; a failed check cannot change live state."""
        trial = self.board.clone()
        trial.add_wall(position, orientation)
        return all(shortest_path(trial, p.position, p.goal_row) is not None
                   for p in players)

    def can_place_wall(self, position, orientation):
        """Read-only validation, shared by mouse preview and actual placement."""
        return (self.winner is None and self.current_player.number_of_walls > 0
                and self.board.is_wall_legal(position, orientation)
                and self._paths_survive(position, orientation, (self.player1, self.player2)))

    def place_wall(self, position, orientation, verify_safety=True):
        # The public entry point always validates, including legacy callers
        # which passed verify_safety=False. Only the tree expands trusted moves.
        if not self.can_place_wall(position, orientation):
            return False
        self._commit_wall(position, orientation)
        return True

    def _commit_wall(self, position, orientation):
        self.board.add_wall(position, orientation)
        self.current_player.add_wall()
        self.switch_turn()

    @staticmethod
    def _path_edges(path):
        return {(a, b) if a < b else (b, a) for a, b in zip(path, path[1:])}

    def get_legal_actions(self):
        """Generate *all* legal moves and walls. No selective removal by score."""
        return list(self.iter_legal_actions())

    def iter_legal_actions(self):
        """Same order, lazily. A cutoff on a pawn avoids generating any walls."""
        if self.winner is not None:
            return
        me, other = self.current_player, self.next_player
        moves = self.board.get_legal_moves(me.position, other.position)
        # Shared ordering for both algorithms; ties keep deterministic order.
        moves.sort(key=lambda p: abs(me.goal_row - p[0]))
        for p in moves:
            yield ('move', p)
        if me.number_of_walls <= 0 or self.board.total_walls_count() >= TOTAL_WALLS:
            return

        # A wall missing a known route cannot destroy that route. This is an
        # exact shortcut, not a heuristic: recheck every route it does hit.
        my_path = shortest_path_cells(self.board, me.position, me.goal_row)
        other_path = shortest_path_cells(self.board, other.position, other.goal_row)
        if my_path is None or other_path is None:
            return
        mine, theirs = self._path_edges(my_path), self._path_edges(other_path)
        rest = []
        for (pos, axis), (first, second) in WALL_LINKS.items():
            if not self.board.is_wall_legal(pos, axis):
                continue
            hits_me = first in mine or second in mine
            hits_them = first in theirs or second in theirs
            if hits_me or hits_them:
                if hits_me and hits_them:
                    affected = (me, other)
                else:
                    affected = (me,) if hits_me else (other,)
                if not self._paths_survive(pos, axis, affected):
                    continue
            if hits_them:
                yield ('wall', pos, axis)
            else:
                rest.append(('wall', pos, axis))
        yield from rest

    def clone(self):
        other = GameState.__new__(GameState)
        other.board = self.board.clone()
        other.player1, other.player2 = copy(self.player1), copy(self.player2)
        if self.current_player is self.player1:
            other.current_player, other.next_player = other.player1, other.player2
        else:
            other.current_player, other.next_player = other.player2, other.player1
        other.winner = None
        if self.winner is not None:
            other.winner = other.player1 if self.winner is self.player1 else other.player2
        other.vs_ai = self.vs_ai
        return other

    def _child_for_legal_action(self, action):
        """Tree expansion only; action must come from this state's legal list."""
        child = self.clone()
        if action[0] == 'wall':
            child._commit_wall(action[1], action[2])
        elif not child.move_player(action[1]):
            raise ValueError('Inconsistent move generator')
        return child

    def apply_action(self, action, verify_safety=True):
        if not action:
            return False
        if action[0] == 'move' and len(action) == 2:
            return self.move_player(action[1])
        if action[0] == 'wall' and len(action) == 3:
            return self.place_wall(action[1], action[2])
        return False

    def evaluate(self, is_AI_player1, heuristic='path'):
        """A larger score favours the AI. BFS ignores transient occupancy.

        H1-H3 grant the next mover half a step in an otherwise tied race.
        This is not a uniform offset at every leaf. H4 is the old distance-
        first control. All variants see a legal one-ply win at the horizon.
        """
        if heuristic not in HEURISTICS:
            raise ValueError(f'Unknown heuristic: {heuristic}')
        ai, opp = ((self.player1, self.player2) if is_AI_player1
                   else (self.player2, self.player1))
        if ai.has_won or opp.has_won:
            return 100_000 if ai.has_won else -100_000

        d_ai = shortest_path(self.board, ai.position, ai.goal_row)
        d_opp = shortest_path(self.board, opp.position, opp.goal_row)
        if d_ai is None or d_opp is None:
            raise ValueError('Invalid state: a goal row is unreachable')

        mover = self.current_player
        sign = 1 if mover is ai else -1
        # A win can also be a jump. This checks actual moves, not just d == 1.
        if abs(mover.position[0] - mover.goal_row) <= 2:
            moves = self.board.get_legal_moves(mover.position, self.next_player.position)
            if any(p[0] == mover.goal_row for p in moves):
                return sign * 1000

        if heuristic == 'shortest':
            return -d_ai + 0.001 * d_opp

        tempo = 0.5 * sign if d_ai == d_opp else 0.0
        walls = ai.number_of_walls - opp.number_of_walls
        wall_weight = 0.15 if heuristic == 'wall' else 0.05
        score = (d_opp - d_ai) + tempo + wall_weight * walls
        if heuristic == 'mobility':
            ai_moves = self.board.get_legal_moves(ai.position, opp.position)
            opp_moves = self.board.get_legal_moves(opp.position, ai.position)
            score += 0.25 * (len(ai_moves) - len(opp_moves))
        return score

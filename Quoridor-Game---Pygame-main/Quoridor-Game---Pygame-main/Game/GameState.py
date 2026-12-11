from Game.Board import Board
from Game.Player import Player
from Game.pathfinding import shortest_path
from constants import *
from copy import deepcopy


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
        
    def place_wall(self, position, orientation):
        current_player = self.current_player
        
        if current_player.current_number_of_walls() < 1 or not self.board.is_wall_legal(position, orientation):
            return False
        
        self.board.add_wall(position, orientation)
        
        for player in [current_player, self.next_player]:
            if shortest_path(self.board, player.get_position(), player.goal_row) == None:
                    self.board.remove_wall(position, orientation)
                    return False
        
        current_player.add_wall()
        self.switch_turn()
        return True
        
    def get_legal_actions(self):
        legal_actions = []
        
        #moves
        legal_moves = self.board.get_legal_moves(self.current_player.get_position(), self.next_player.get_position())
        for legal_move in legal_moves:
            legal_actions.append(("move", legal_move))
        
        # walls
        for row in range(GRID_ROW):
            for col in range(GRID_COL):
                for orientation in ['v', 'h']:
                    position = (row, col) 
                    if self.board.is_wall_legal(position, orientation) and shortest_path(self.board, position, self.current_player.goal_row) != None:
                        legal_actions.append(("wall", position, orientation))
                        
        return legal_actions
    
    def clone(self):
        return deepcopy(self)
    
    def apply_action(self, action):
        action_type = action[0]
        
        if action_type == "move": 
            return self.move_player(action[1])
            
        elif action_type == "wall": 
            return self.place_wall(action[1], action[2])
        
        return False
    
    def evaluate(self, is_AI_player1):
        # Instead of AI as an object, we fix it as a fixed player
        # instaed of recieving it from previous states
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

        return distance_score + 0.05 * wall_score



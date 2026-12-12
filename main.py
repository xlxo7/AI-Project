"""Pygame loop. Search runs off the UI thread; only this loop commits moves."""
import argparse
from concurrent.futures import ThreadPoolExecutor

import pygame

from UI.Renderer import Renderer
from UI.StartScreen import StartScreen
from constants import *
from utils_functions import create_game, pixels_to_cells, pixels_to_wall_position
from AI.AIAgent import AIAgent
from Game.GameState import HEURISTICS

DEFAULT_HEURISTIC = 'path'


def handle_board_click(state, mouse_position, orientation):
    """One click has exactly one meaning. Invalid wall attempts never move a pawn."""
    anchor = pixels_to_wall_position(mouse_position, orientation)
    if anchor is not None:
        return state.place_wall(anchor, orientation)
    cell = pixels_to_cells(mouse_position)
    return cell is not None and state.move_player(cell)


def wall_preview(state, mouse_position, orientation):
    anchor = pixels_to_wall_position(mouse_position, orientation)
    if anchor is None or state.winner is not None:
        return None, ILLEGAL_WALL_COLOR
    valid = state.can_place_wall(anchor, orientation)
    return anchor, LEGAL_WALL_COLOR if valid else ILLEGAL_WALL_COLOR


def initialize_game(game_config, depth, heuristic=DEFAULT_HEURISTIC):
    game_state, human_player, ai_player = create_game(game_config)

    ai_agent = (
        AIAgent(game_state, depth, heuristic)
        if game_config["mode"] == "ai"
        else None
    )

    wall_orientation = 'h'

    return game_state, human_player, ai_player, ai_agent, wall_orientation


def main(depth=2, heuristic=DEFAULT_HEURISTIC):
    pygame.init()
    try:
        with ThreadPoolExecutor(max_workers=1, thread_name_prefix='ai') as worker:
            _event_loop(depth, heuristic, worker)
    finally:
        pygame.quit()


def _event_loop(depth, heuristic, worker):
    pending = None

    window = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("Quoridor")

    start_screen = StartScreen(window)
    renderer = Renderer(window)

    clock = pygame.time.Clock()

    app_state = "menu"
    game_state = None
    game_config = None

    human_player = None
    ai_player = None
    ai_agent = None

    wall_orientation = 'h'
    running = True

    while running:
        clock.tick(60)

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False
                continue

            if app_state == "menu":
                settings = start_screen.handle_event(event)

                if settings is not None:
                    game_config = settings
                    game_state, human_player, ai_player, ai_agent, wall_orientation = initialize_game(
                        game_config, depth, heuristic
                    )
                    app_state = "game"

                    continue

            if app_state != "game":
                continue

            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_h:
                    wall_orientation = 'h'

                elif event.key == pygame.K_v:
                    wall_orientation = 'v'

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:

                mouse_position = event.pos

                # RESTART BUTTON
                if game_state.winner is not None:
                    restart_rect = renderer.get_restart_button_rect()

                    if restart_rect.collidepoint(mouse_position):
                        game_state, human_player, ai_player, ai_agent, wall_orientation = initialize_game(
                            game_config, depth, heuristic
                        )

                    continue

                if game_config["mode"] == "ai":
                    if game_state.current_player != human_player:
                        continue

                horizontal_rect, vertical_rect = renderer.get_wall_control_rects()

                if horizontal_rect.collidepoint(mouse_position):
                    wall_orientation = 'h'
                    continue

                if vertical_rect.collidepoint(mouse_position):
                    wall_orientation = 'v'
                    continue

                handle_board_click(game_state, mouse_position, wall_orientation)

        if not running:
            break

        if app_state == "menu":
            start_screen.draw()
            pygame.display.update()
            continue

        ai_turn = game_state.current_player is ai_player
        if ai_turn:
            wall_position, preview_color = None, ILLEGAL_WALL_COLOR
        else:
            wall_position, preview_color = wall_preview(
                game_state, pygame.mouse.get_pos(), wall_orientation)

        legal_moves = game_state.board.get_legal_moves(
            game_state.current_player.position, game_state.next_player.position)

        window.fill(WINDOW_BACKGROUND)

        renderer.draw_board()
        renderer.draw_walls(game_state.board)
        if game_state.current_player != ai_player:
            renderer.draw_legal_moves(legal_moves)

        renderer.draw_wall_preview(
            wall_position,
            wall_orientation,
            preview_color
        )

        renderer.draw_player(game_state.current_player)
        renderer.draw_player(game_state.next_player)

        renderer.draw_player_panel(
            game_state.player1,
            LEFT_PANEL_X,
            game_state.current_player == game_state.player1
        )

        renderer.draw_player_panel(
            game_state.player2,
            RIGHT_PANEL_X,
            game_state.current_player == game_state.player2
        )

        renderer.draw_wall_controls(wall_orientation)
        renderer.draw_top_bar(game_state.current_player)

        if game_state.winner is not None:
            renderer.draw_winner_screen(game_state.winner)

        pygame.display.update()

        # During this job the live board is read-only: clicks are ignored on
        # the AI's turn, each search child is a clone, and drawing stays here.
        if ai_turn and game_state.winner is None:
            if pending is None:
                pending = worker.submit(ai_agent.get_best_action,
                                        ai_player is game_state.player1)
            elif pending.done():
                action = pending.result()
                pending = None
                if not game_state.apply_action(action):
                    raise RuntimeError('The AI returned an invalid action')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Play Quoridor on the original board.')
    parser.add_argument('--depth', type=int, choices=(1, 2), default=2)
    parser.add_argument('--heuristic', choices=HEURISTICS, default=DEFAULT_HEURISTIC)
    options = parser.parse_args()
    main(options.depth, options.heuristic)

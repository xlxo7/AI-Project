"""Run the real Pygame loop with scripted events on an off-screen display."""
import os
import unittest
from unittest.mock import patch

os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')
os.environ.setdefault('PYGAME_HIDE_SUPPORT_PROMPT', '1')
import pygame
import main
from utils_functions import center


def click(x, y):
    return pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(x, y))


class WindowIntegration(unittest.TestCase):
    def test_computer_replies_and_ui_can_quit(self):
        for color, button, destination in [('blue', 410, (1, 4)), ('red', 700, (7, 4))]:
            created = []
            init = main.initialize_game
            frames = 0

            def capture(*args):
                game = init(*args)
                created.append(game)
                return game

            def events():
                nonlocal frames
                frames += 1
                if frames == 1:
                    return []  # draw the original menu
                if frames == 2:
                    return [click(button, 492), click(550, 590)]
                if frames == 3:
                    return [click(*center(destination))]
                s, human, ai, agent, _ = created[0]
                if s.current_player is human or frames > 300:
                    return [pygame.event.Event(pygame.QUIT)]
                return []

            with patch('main.initialize_game', side_effect=capture), patch('pygame.event.get', side_effect=events):
                main.main()
            s, human, ai, agent, _ = created[0]
            self.assertEqual(human.position, destination, color)
            self.assertIs(s.current_player, human)
            self.assertLessEqual(frames, 300)
            self.assertGreater(agent.stats.nodes, 1)
            self.assertTrue(ai.position != ai.initial_position or ai.number_of_walls < 10)
            self.assertFalse(pygame.get_init())

    def test_finish_and_play_again_in_two_player_mode(self):
        init = main.initialize_game
        created = []

        def capture(*args):
            game = init(*args)
            if not created:
                game[0].player1.set_position((7, 3))
            created.append(game)
            return game

        sequence = iter([[click(750, 245), click(500, 595)],
                         [click(*center((8, 3)))], [click(600, 475)],
                         [pygame.event.Event(pygame.QUIT)]])
        with patch('main.initialize_game', side_effect=capture), patch('pygame.event.get', side_effect=sequence):
            main.main()
        self.assertEqual(len(created), 2)
        self.assertIs(created[0][0].winner, created[0][0].player1)
        self.assertIsNone(created[1][0].winner)
        self.assertEqual(created[1][0].player1.position, (0, 4))
        self.assertIsNone(created[1][3])

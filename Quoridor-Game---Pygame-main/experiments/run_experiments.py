#!/usr/bin/env python3
"""Controlled experiments for the Quoridor AI.

The script plays AI-vs-AI games on randomly initialised (but legal) boards and
records the outcome, game length, wall usage and decision time.  It is used to
produce the tables and plots in the project report.
"""

from __future__ import annotations

import argparse
import json
import random
import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1] / "Quoridor-Game---Pygame-main"
sys.path.insert(0, str(PROJECT_ROOT))

from AI.AIAgent import AIAgent  # noqa: E402
from Game.GameState import GameState  # noqa: E402


def randomise_board(state: GameState, number_of_walls: int, rng: random.Random) -> None:
    """Place a small random number of legal walls before the game starts."""
    placed = 0
    attempts = 0
    while placed < number_of_walls and attempts < 200:
        attempts += 1
        walls = [action for action in state.get_legal_actions() if action[0] == 'wall']
        if not walls:
            break
        action = rng.choice(walls)
        if state.apply_action(action, verify_safety=True):
            placed += 1


def play_game(heuristic_player1: str, heuristic_player2: str, depth: int,
              seed: int, max_moves: int = 100, initial_walls: int = 2) -> dict:
    """Play one deterministic game and return a JSON-serialisable record."""
    rng = random.Random(seed)
    state = GameState()
    randomise_board(state, initial_walls, rng)

    moves = 0
    wall_moves = 0
    decision_times = []
    start_time = time.perf_counter()

    while state.winner is None and moves < max_moves:
        heuristic = heuristic_player1 if state.current_player is state.player1 else heuristic_player2
        agent = AIAgent(state, depth=depth, heuristic=heuristic)

        decision_start = time.perf_counter()
        action = agent.get_best_action(state.current_player is state.player1)
        decision_times.append(time.perf_counter() - decision_start)

        if action is None:
            return {
                "depth": depth,
                "heuristic_player1": heuristic_player1,
                "heuristic_player2": heuristic_player2,
                "seed": seed,
                "winner": "stuck",
                "moves": moves,
                "wall_moves": wall_moves,
                "duration_s": time.perf_counter() - start_time,
                "average_decision_s": (sum(decision_times) / len(decision_times)) if decision_times else 0.0,
            }

        if action[0] == 'wall':
            wall_moves += 1
        state.apply_action(action, verify_safety=True)
        moves += 1

    winner = state.winner.name if state.winner is not None else "draw"
    return {
        "depth": depth,
        "heuristic_player1": heuristic_player1,
        "heuristic_player2": heuristic_player2,
        "seed": seed,
        "winner": winner,
        "moves": moves,
        "wall_moves": wall_moves,
        "duration_s": time.perf_counter() - start_time,
        "average_decision_s": (sum(decision_times) / len(decision_times)) if decision_times else 0.0,
    }


def heuristic_experiment(pairs: list[tuple[str, str]], depth: int, seeds: int,
                         max_moves: int, initial_walls: int, output: Path) -> list[dict]:
    records = []
    for heuristic_a, heuristic_b in pairs:
        for seed in range(seeds):
            # Both colour assignments are tested so that the first-move
            # advantage does not favour one heuristic.
            for first, second in ((heuristic_a, heuristic_b), (heuristic_b, heuristic_a)):
                record = play_game(first, second, depth, seed, max_moves, initial_walls)
                record["experiment"] = "heuristic_comparison"
                record["pair"] = [heuristic_a, heuristic_b]
                records.append(record)
                print(json.dumps(record), flush=True)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open('w', encoding='utf-8') as handle:
        for record in records:
            handle.write(json.dumps(record) + '\n')
    return records


def depth_experiment(heuristic: str, seeds: int, max_moves: int,
                     initial_walls: int, output: Path) -> list[dict]:
    records = []
    for seed in range(seeds):
        for depth in (1, 2):
            record = play_game(heuristic, heuristic, depth, seed, max_moves, initial_walls)
            record["experiment"] = "depth_comparison"
            record["depth_a"] = depth
            records.append(record)
            print(json.dumps(record), flush=True)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open('w', encoding='utf-8') as handle:
        for record in records:
            handle.write(json.dumps(record) + '\n')
    return records


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--mode', choices=('heuristic', 'depth'), default='heuristic')
    parser.add_argument('--depth', type=int, default=2)
    parser.add_argument('--seeds', type=int, default=6)
    parser.add_argument('--max-moves', type=int, default=100)
    parser.add_argument('--initial-walls', type=int, default=2)
    parser.add_argument('--pairs', default='path:mobility,path:wall,mobility:wall')
    parser.add_argument('--output', type=Path, default=Path(__file__).with_name('results'))
    args = parser.parse_args()

    args.output.mkdir(parents=True, exist_ok=True)
    if args.mode == 'heuristic':
        pairs = [tuple(pair.split(':')) for pair in args.pairs.split(',')]
        heuristic_experiment(pairs, args.depth, args.seeds, args.max_moves, args.initial_walls,
                             args.output / f'heuristic_depth{args.depth}.jsonl')
    else:
        depth_experiment('path', args.seeds, args.max_moves, args.initial_walls,
                         args.output / f'depth_{args.seeds}games.jsonl')


if __name__ == '__main__':
    main()

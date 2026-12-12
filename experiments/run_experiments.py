"""Rebuild raw measurements with the actual agent. No GUI, opening book or learning.

Run from the project root: python experiments/run_experiments.py
Use a separate --output directory to preserve the supplied measurements.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import platform
import random
import sys
from datetime import datetime, timezone
from itertools import combinations
from statistics import median
from time import perf_counter_ns

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from AI.AIAgent import AIAgent
from Game.GameState import GameState, HEURISTICS

ALGORITHMS = ('minimax', 'alpha_beta')


def source_digest():
    files = sorted([*ROOT.glob('AI/*.py'), *ROOT.glob('Game/*.py'),
                    ROOT / 'constants.py', ROOT / 'utils_functions.py', Path(__file__).resolve()])
    digest = hashlib.sha256()
    for path in files:
        digest.update(path.relative_to(ROOT).as_posix().encode())
        digest.update(path.read_bytes().replace(b'\r\n', b'\n'))
    return digest.hexdigest()


def metadata(args):
    cpu = platform.processor()
    info = Path('/proc/cpuinfo')
    if info.exists():
        cpu = next((line.split(':', 1)[-1].strip() for line in info.read_text().splitlines()
                    if line.startswith('model name')), cpu)
    return dict(start_utc=datetime.now(timezone.utc).isoformat(),
                system=platform.system(), architecture=platform.machine(), cpu=cpu,
                logical_cpus=os.cpu_count(), python=platform.python_version(),
                implementation=platform.python_implementation(), seeds=args.seeds,
                repeats=args.repeats, max_plies=args.max_plies, timer='time.perf_counter_ns',
                algorithms=ALGORITHMS, heuristics=HEURISTICS, engine_sha256=source_digest())


def play(state, action):
    if action is None or not state.apply_action(action):
        raise RuntimeError(f'Unexpected illegal action: {action}')


def fixtures():
    """All positions are reachable from the standard opening. Coordinates are zero-based."""
    detour = [('move', (1, 4)), ('move', (7, 4)), ('wall', (5, 3), 'h'),
              ('wall', (2, 4), 'h'), ('move', (2, 4)), ('move', (6, 4)),
              ('wall', (1, 2), 'v'), ('wall', (5, 5), 'v'), ('move', (2, 3))]
    gate = [('wall', (7, 2), 'v'), ('wall', (7, 4), 'v')]
    p1 = [(1, 4), (2, 4), (2, 3), (2, 2), (3, 2), (3, 1), (4, 1), (5, 1), (6, 1)]
    p2 = [(8, 5), (8, 6), (7, 6), (6, 6), (5, 6), (4, 6), (3, 6), (2, 6), (1, 6)]
    threat = [('move', p) for pair in zip(p1, p2) for p in pair]
    return {'Opening': [], 'Detour': detour, 'Last exit': gate, 'Threat': threat}


def setup(actions):
    state = GameState()
    for action in actions:
        play(state, action)
    if state.winner:
        raise RuntimeError('A fixture cannot have a winner')
    return state


def decision(state, depth, heuristic, algorithm='alpha_beta'):
    agent = AIAgent(state, depth, heuristic, algorithm)
    side = state.current_player is state.player1
    start = perf_counter_ns()
    action = agent.get_best_action(side)
    elapsed = perf_counter_ns() - start
    return action, dict(action=json.dumps(action), score=agent.last_score,
                        nodes=agent.stats.nodes, leaves=agent.stats.leaves,
                        expanded=agent.stats.expanded, cutoffs=agent.stats.cutoffs,
                        decision_ns=elapsed)


def search_benchmark(repeats, folder):
    rows = []
    # One untimed call per engine to prime Python code paths.
    for algo in ALGORITHMS:
        decision(GameState(), 2, 'path', algo)
    for i, (case, history) in enumerate(fixtures().items()):
        s = setup(history)
        for j, h in enumerate(HEURISTICS):
            for depth in (1, 2):
                for rep in range(repeats):
                    reverse = (i + j + rep + depth) % 2
                    algorithms = ALGORITHMS[::-1] if reverse else ALGORITHMS
                    results = {}
                    for turn, algo in enumerate(algorithms):
                        action, result = decision(s, depth, h, algo)
                        play(s.clone(), action)
                        rows.append(dict(position=case, to_move=1 if s.current_player is s.player1 else 2,
                                         heuristic=h, depth=depth, repeat=rep+1, order=turn+1,
                                         algorithm=algo, **result))
                        results[algo] = result
                    plain, ab = (results[k] for k in ALGORITHMS)
                    if (plain['action'] != ab['action'] or plain['score'] != ab['score']
                            or ab['nodes'] > plain['nodes']):
                        raise AssertionError((case, h, depth, results))
        print(f'Search checked: {case} ({len(rows)} raw calls so far)', flush=True)
    save_csv(folder / 'search.csv', rows)
    return rows


def start_walls(seed):
    """Seed zero is the standard board. All other starts use balanced wall budgets."""
    rng, s = random.Random(seed), GameState()
    count = 0 if seed == 0 else (2, 4, 6)[(seed - 1) % 3]
    actions = []
    for _ in range(count):
        walls = [a for a in s.get_legal_actions() if a[0] == 'wall']
        candidate = rng.choice(walls)
        play(s, candidate)
        actions.append(candidate)
    return actions


def match(game_id, kind, seed, opening, first, second, limit):
    state = setup(opening)
    if state.current_player is not state.player1:
        raise RuntimeError('Use an even number of setup moves')
    record = dict(game=game_id, experiment=kind, seed=seed, initial_walls=len(opening),
                  p1=first[0], p2=second[0], depth1=first[1], depth2=second[1])
    turns = []
    walls = [0, 0]
    start = perf_counter_ns()
    while not state.winner and len(turns) < limit:
        i = 0 if state.current_player is state.player1 else 1
        h, d = (first, second)[i]
        action, result = decision(state, d, h)
        play(state, action)
        walls[i] += int(action[0] == 'wall')
        turns.append(dict(game=game_id, ply=len(turns)+1, seat=i+1, heuristic=h,
                          depth=d, **result))
    record['duration_ns'] = perf_counter_ns() - start
    winner = 0 if state.winner is None else (1 if state.winner is state.player1 else 2)
    record.update(winner=winner, plies=len(turns), walls1=walls[0], walls2=walls[1],
                  reason='limit' if not winner else 'goal')
    return record, turns


def tournament(starts, limit, folder):
    games, turns = [], []
    pairs = [('heuristic', (a, 2), (b, 2)) for a, b in combinations(HEURISTICS, 2)]
    pairs += [('depth', ('path', 1), ('path', 2))]
    for kind, a, b in pairs:
        for seed, opening in enumerate(starts):
            for first, second in ((a, b), (b, a)):
                game, log = match(len(games)+1, kind, seed, opening, first, second, limit)
                games.append(game)
                turns.extend(log)
        print('Played', a, 'vs', b, '| total games:', len(games), flush=True)
    save_csv(folder / 'games.csv', games)
    save_csv(folder / 'moves.csv', turns)
    return games, turns


def save_csv(path, rows):
    with path.open('w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def save_json(path, data):
    path.write_text(json.dumps(data, indent=2) + '\n', encoding='utf-8')


def summarize(search, games, moves, folder):
    totals = []
    for case in fixtures():
        for h in HEURISTICS:
            for d in (1, 2):
                group = [r for r in search if (r['position'], r['heuristic'], r['depth']) == (case, h, d)]
                m, a = ([r for r in group if r['algorithm'] == algo] for algo in ALGORITHMS)
                if len({(r['score'], r['action']) for r in group}) != 1:
                    raise AssertionError('Search mismatch or non-determinism')
                mm, ab = (median(r['decision_ns'] for r in records)/1e6 for records in (m, a))
                totals.append(dict(position=case, heuristic=h, depth=d, score=m[0]['score'],
                                   action=m[0]['action'], minimax_nodes=m[0]['nodes'],
                                   ab_nodes=a[0]['nodes'], ab_cutoffs=a[0]['cutoffs'],
                                   nodes_saved=m[0]['nodes']-a[0]['nodes'],
                                   minimax_ms=round(mm, 5), ab_ms=round(ab, 5),
                                   speedup=round(mm / ab, 4)))
    save_csv(folder / 'search_summary.csv', totals)
    performance = []
    for kind, agents in [('heuristic', HEURISTICS), ('depth', (1, 2))]:
        for h in agents:
            matches = [g for g in games if g['experiment'] == kind]
            seat_field = 'p' if kind == 'heuristic' else 'depth'
            seats = {g['game']: i for g in matches for i in (1, 2) if g[seat_field+str(i)] == h}
            played = [g for g in matches if g['game'] in seats]
            wins = sum(g['winner'] == seats[g['game']] for g in played)
            draws = sum(g['winner'] == 0 for g in played)
            decisions = [r['decision_ns'] / 1e6 for r in moves if seats.get(r['game']) == r['seat']]
            walls = sum(g['walls'+str(seats[g['game']])] for g in played)
            performance.append(dict(experiment=kind, agent=h, games=len(played), wins=wins,
                                    losses=len(played)-wins-draws, draws=draws,
                                    win_pct=round(100*wins/len(played), 2),
                                    mean_own_walls=round(walls/len(played), 3),
                                    mean_plies=round(sum(g['plies'] for g in played)/len(played), 3),
                                    decisions=len(decisions), median_ms=round(median(decisions), 4),
                                    mean_ms=round(sum(decisions)/len(decisions), 4)))
    save_csv(folder / 'game_summary.csv', performance)
    for row in performance:
        print(row, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=Path(__file__).parent / 'rerun')
    parser.add_argument('--seeds', type=int, default=12)
    parser.add_argument('--repeats', type=int, default=4)
    parser.add_argument('--max-plies', type=int, default=100)
    args = parser.parse_args()
    if min(args.repeats, args.seeds, args.max_plies) < 1:
        parser.error('Counts must be positive')
    out = args.output
    out.mkdir(parents=True, exist_ok=True)
    meta = metadata(args)
    starts = [start_walls(i) for i in range(args.seeds)]
    save_json(out / 'openings.json', dict(fixtures=fixtures(), starts=starts))
    rows = search_benchmark(args.repeats, out)
    games, turns = tournament(starts, args.max_plies, out)
    summarize(rows, games, turns, out)
    meta.update(end_utc=datetime.now(timezone.utc).isoformat(), decisions=len(turns),
                games=len(games), search_calls=len(rows))
    save_json(out / 'metadata.json', meta)
    print('All comparisons agreed; results written to', out, flush=True)


if __name__ == '__main__':
    main()

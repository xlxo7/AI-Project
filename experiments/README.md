# AI-vs-AI Experiments

This folder contains the experiment driver and the raw measurements used to produce the quantitative sections of the project report.

## What was run

The formal run was:

```bash
python experiments/run_experiments.py --output experiments/results --seeds 12 --repeats 4 --max-plies 100
```

It records:

- `openings.json` — the four reachable fixtures (Opening, Detour, Last exit, Threat) and the 12 starting configurations (seed 0 = standard board; seeds 1-11 = 2, 4 or 6 legal walls pre-placed, alternating between player 1 and player 2).
- `search.csv` — 256 raw calls: 4 fixtures × 4 heuristics × depths 1 and 2 × 2 engines × 4 repeats. Each row stores action, score, nodes, leaves, expanded, cutoffs, and median decision time (`time.perf_counter_ns`).
- `search_summary.csv` — one row per (position, heuristic, depth), reporting the median decision time and node counts for both engines and the node-reduction percentage.
- `games.csv` — 168 games (6 heuristic pairs × 12 seeds × 2 seat swaps = 144, plus the depth comparison, 1 pair × 12 seeds × 2 seat swaps = 24).
- `moves.csv` — 8,734 logged decisions with seat, heuristic, depth, action, score, nodes, and decision time.
- `game_summary.csv` — wins, losses, draws, mean walls, mean plies, and decision-time statistics per heuristic and per depth.
- `metadata.json` — start/end UTC times, machine and Python information, the seed/repeat/limit configuration, and the SHA-256 of the engine sources so the run can be traced back to the code that produced it.

## Protocol

- Every game starts from a legal opening (seed 0 is the standard board; all others receive a balanced 2, 4 or 6 legal-wall setup).
- Each pair of heuristics is played under both colour assignments (seat swap), so any advantage of moving first is balanced.
- Depth-1 versus depth-2 depth comparison uses the same `path` heuristic on both sides.
- The move limit is set to 100 plies; a game that reaches the limit is counted as a draw for reporting purposes only and is never counted as a win.
- Every search result is verified: the minimax and alpha-beta engines must return the same action and score at the same depth, and the alpha-beta node count must not exceed the minimax node count.

## Results

All 168 games ended with a goal-row win (no draws); all moves are reproducible from the seed/opening stored in `openings.json`.

See `docs/report.md` (Section 5) for the full tables and discussion.

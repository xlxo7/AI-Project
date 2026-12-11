# AI-vs-AI Experiments

This folder contains the experiment driver and the raw results used to produce the quantitative sections of the project report.

## Running an experiment

Example: compare H1, H2 and H3 at search depth 2, with six seeds and a colour swap within each seed:

```bash
cd Quoridor-Game---Pygame-main/experiments
python run_experiments.py --mode heuristic --depth 2 --seeds 6
```

This writes `results/heuristic_depth2.jsonl`; each line records one completed game.

Example: measure the effect of search depth:

```bash
python run_experiments.py --mode depth --seeds 6 --max-moves 100 --initial-walls 2
```

## Protocol

- Every game starts from the standard position and then receives a fixed number of random legal walls (two by default) before the first move.
- Each game uses a specified random seed; there is no randomness inside the search, so a given seed reproduces the same game.
- Within each seed the colours of the two players are swapped, which balances the advantage of moving first.
- Play stops when a pawn reaches the goal row or when the move limit is reached (100 by default).
- Each record stores the depth, the evaluation function used by each player, the game result, the number of moves, the number of walls placed, the game duration and the mean decision time.

## Results

- `results/heuristic_depth2.jsonl` — H1/H2/H3 comparison at depth 2 (36 games).
- `results/depth_6games.jsonl` — depth-1 versus depth-2 comparison (12 games).

## Measuring node counts

The Minimax-versus-Alpha-Beta node comparison in the report was obtained by wrapping the local counter around the recursive functions; those counts are not stored in the JSONL files. The measurement can be repeated interactively by instrumenting `alpha_beta` or `minimax` in a notebook-style session.

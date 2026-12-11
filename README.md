# Intelligent Quoridor Player (Minimax + Alpha-Beta)

A 9×9 Quoridor implementation in Python with a Pygame interface and an AI opponent that combines Minimax search with Alpha-Beta pruning and an evaluation function built on a shortest-path (BFS) search for both pawns, under a strict no-trapping rule.

## Features

- Play against the computer or between two players on the same machine.
- Highlighting of legal moves and a wall preview (green = legal, red = illegal) before committing.
- Full implementation of the jump rule and the diagonal sidestep fallback.
- A no-trapping check on every wall placement, backed by path search.
- Win screen with a restart button.
- A unit-test suite under `tests/`.

## Project layout

```
Quoridor-Game---Pygame-main/
├── main.py                 # main game loop
├── constants.py            # board size and colour constants
├── utils_functions.py      # coordinate conversion and game factory
├── Game/
│   ├── Board.py            # walls and legal-move generation
│   ├── GameState.py        # rules and state transitions
│   ├── Player.py           # pawn and wall budget
│   └── pathfinding.py      # BFS and shortest path
├── AI/
│   ├── AIAgent.py          # root-level move selection
│   ├── alpha_beta.py       # pruned negamax search
│   └── minimax.py          # plain Minimax baseline
├── UI/
│   ├── Renderer.py         # board, walls, previews and panels
│   └── StartScreen.py      # mode selection screen
├── tests/                  # unit tests (18 tests)
├── experiments/            # AI-vs-AI experiment driver and raw results
└── docs/                   # report (Markdown, DOCX, HTML), figures, build scripts
```

## Running the game

Create a virtual environment and install Pygame:

```bash
python3 -m venv .venv
source .venv/bin/activate        # Linux / macOS
# .venv\Scripts\activate         # Windows
pip install pygame
python Quoridor-Game---Pygame-main/Quoridor-Game---Pygame-main/main.py
```

The game also runs directly from inside its package folder once Pygame is installed.

## Tests

```bash
cd Quoridor-Game---Pygame-main/Quoridor-Game---Pygame-main
python -m unittest discover -s tests
```

## Experiments

The AI-versus-AI experiment driver lives in `experiments/run_experiments.py`, with raw results in `experiments/results/`. See `experiments/README.md` for the available modes and flags.

## Documentation

All project documentation is in English and lives in `docs/`:

- `docs/Quoridor_Project_Report.docx` — formatted report for submission (Word).
- `docs/Quoridor_Project_Report.html` — the same report rendered as a single self-contained HTML page (figures embedded).
- `docs/report.md` — Markdown source of the report.
- `docs/Cover_Sheet.docx` — the one-page cover sheet to print and bring to the discussion session.
- `docs/build_report.py`, `docs/build_cover.py`, `docs/build_html_preview.py` — build scripts for the three formats above.
- `docs/make_figures.py` — regenerates the nine figures with matplotlib.

Team member names, student IDs, level, department and per-member roles are still placeholders in `report.md` (section 9.1) and on the cover sheet; they must be filled in before submission.

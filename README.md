# Intelligent Quoridor Player (Minimax + Alpha-Beta + Heuristic Evaluation)

A 9×9 Quoridor implementation in Python and Pygame with an AI opponent that combines Minimax search with Alpha-Beta pruning and a heuristic evaluation function built on a BFS shortest-path search for both pawns, under a strict no-trapping rule.

## Features

- Play against the computer or between two players on the same machine.
- Highlighting of legal moves and a wall preview (green = legal, red = illegal) before committing.
- Full implementation of the jump rule and the diagonal sidestep fallback.
- A strict no-trapping check on every wall placement, backed by BFS.
- A start screen (mode, names, colour) and a winner screen with a restart button.
- Four evaluation heuristics (`path`, `mobility`, `wall`, `shortest`) with Alpha-Beta pruning and root-window search, measured in `experiments/results/`.
- A unit-test suite under `tests/` (41 tests).

## Project layout

```
AI-Project/
├── main.py                   # main game loop (CLI flags: --depth, --heuristic)
├── constants.py              # board size and colours
├── utils_functions.py        # coordinate conversion and game factory
├── Game/                     # game engine (Board, GameState, Player, pathfinding)
├── AI/                        # AIAgent, alpha_beta, minimax, search_support
├── UI/                        # Renderer and StartScreen (original colours/design preserved)
├── tests/                     # unit tests (41 tests)
├── experiments/               # AI-vs-AI driver and verified raw results
├── docs/                      # report (Markdown/DOCX/HTML), literature review, cover sheet
└── requirements.txt
```

## Setup and running

```bash
python3 -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python main.py
# optional: python main.py --depth 2 --heuristic path
```

The first turn is from the human side; after the first reply the screen remains usable while the AI searches in the background.

## Tests

```bash
python -m unittest discover -s tests -v
```

All 41 tests pass. The window tests additionally pass under `SDL_VIDEODRIVER=x11 xvfb-run -a python -m unittest tests.test_window -v`.

## Experiments

```bash
# Reproduce the committed measurements (uses the same code, writes to a new folder)
python experiments/run_experiments.py --output experiments/rerun --seeds 12 --repeats 4 --max-plies 100

# The committed measurements live in experiments/results/ (CSV/JSON).
```

See `experiments/README.md` for the protocol and the recorded metadata.

## Documentation

- `docs/report.md` — Markdown source of the final report.
- `docs/Quoridor_Project_Report.docx` / `docs/Quoridor_Project_Report.html` — formatted report (Word + HTML preview).
- `docs/Literature_Review.md` / `docs/Literature_Review.docx` — six reviewed studies.
- `docs/Cover_Sheet.docx` — print and bring to the discussion session.
- `docs/Discussion_Guide.md` — talking points for the session.
- `docs/figures/` — diagrams and charts generated from the experiment results.

Team member names, student IDs, level, department and per-member roles are placeholders; they must be filled in before submission. The codebase is not marked final until the instructor's required cover sheet and report fields are completed.

## Uploading to GitHub

The repository should not be uploaded to `main`. The working branch is `fix/quoridor-checked`; after review, open a pull request to `main` or push the branch (`git push origin fix/quoridor-checked`) and discuss from there.

The original repositories (`xlxo7/AI-Project` and `xlxo7/Quoridor-Game`) are unchanged. Do not push to `main` or delete or rename the original files.

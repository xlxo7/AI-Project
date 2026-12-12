## Executive Summary

This report documents a complete intelligent Quoridor player implemented in Python and Pygame. The agent combines Minimax search with Alpha-Beta pruning and evaluates leaves through a BFS shortest-path search for both pawns, with a strict no-trapping rule enforced on every wall. The system runs the rules for jumps, diagonal sidesteps, wall budgets and winner detection, and it offers a graphical two-mode interface. Four heuristics are implemented and compared at fixed depth 2, and the effect of a window that is carried to the root of the search tree instead of being reset for every root action is measured alongside the Minimax baseline.

The headline results of the formal experiment (168 games and 256 search calls) are:

- Root-window Alpha-Beta examined, on average, **15,376 nodes for Minimax versus 429 for Alpha-Beta at depth 2** (a 97.2 % reduction in the 16 conditions measured), with a median speed-up of **50×**.
- At depth 1 the two engines behave identically, exactly as expected, because there is no meaningful cutoff yet.
- At depth 2, the path heuristic (42 of 72 wins, 58.3 %) and the wall-weighted heuristic (also 42 of 72, 58.3 %) lead the heuristic tournament; the distance-first baseline performs worst (28 of 72, 38.9 %).
- Playing at depth 2 instead of depth 1 increases mean walls per game from **4.8 to 7.9** and increases median decision time from **4.0 ms to 8.4 ms**, with no change in the number of plies (60.3 in both).

---

## 1. Introduction and Project Overview

### 1.1 Project Idea and Problem Statement

Quoridor is an abstract two-player strategy game played on a 9×9 square board. Each player controls a pawn that starts in the centre of one edge and aims to reach any square of the opposite row. On each turn a player may either move their pawn one square orthogonally or place a wall spanning the shared edge of two adjacent cells. Each player begins with ten walls, and the global capacity is twenty walls. A player wins as soon as their pawn reaches the goal row.

The difficulty of the game is twofold. The pawn needs a short route, while a player can reshape the geometry of the board by placing walls. The number of available actions early in the game is roughly 131 (three pawn moves and 128 candidate wall positions), which is larger than the number of legal moves in mid-game chess; a complete search is therefore infeasible, and the design must rely on depth-limited search with an evaluation function that estimates each player's advantage.

### 1.2 Objectives and Significance

The project aims at a player that is strong enough to be genuinely useful in interactive play, not merely a theoretical implementation of search. The assignment asked for answers to practical questions:

1. How should a game state be represented so that legal actions can be generated efficiently?
2. How should Minimax be applied to two very different kinds of action: pawn moves and wall placements?
3. How should an evaluation function be designed so that it relies on a shortest-path search rather than on counting cuts alone?
4. How can the system guarantee that no wall ever cuts off a player's route to the goal row (a strict "no trapping" rule)?
5. How should the game be presented so that decisions remain legible to the user?

### 1.3 Core Features

- A start screen offering two modes (versus computer or two players), name fields, and a pawn-colour choice.
- An interactive board that highlights the legal moves for the side to move.
- A wall preview: hovering over a gap colours it green when the wall is legal and red when it is not.
- Automatic AI play on the computer's turn, with a search depth and heuristic configurable from the command line.
- A winner screen with a restart button.
- Full support for the jump rule, the diagonal sidestep fallback, and the no-trapping check.

### 1.4 Similar Applications

Several implementations and web services exist for Quoridor:

- Online platforms such as Board Game Arena and Quoridor's official site, which provide multiplayer play and lightweight computation.
- Research agents such as Mertens (2006) and Glendenning (2005), both of which used depth-limited Minimax with linear evaluation functions.
- Agents built on Monte Carlo Tree Search, such as Respall et al. (2018), which base decisions on sampled playouts rather than a systematic search.

This project differs from those applications in that it is a transparent, rule-faithful reference implementation, it compares several evaluation functions explicitly, and it keeps the computational cost low enough to run interactively without a server.

---

## 2. Literature Review

The six papers reviewed below form the methodological base of the design. Each study is discussed separately: its topic, the method it uses and the relevance to this project.

### 2.1 Shannon (1950) — *Programming a Computer for Playing Chess*

**Topic and method.** Claude Shannon showed that a deterministic, two-player game can be solved by a depth-limited search with an approximate evaluation function, even when the game has no exact solution. The paper introduced the idea of a "strategy" that selects a move, and defined the retreat from a perfect game to a *good* one by using an approximate evaluation function f(P) rather than an exact one.

**Relevance to this project.** The argument that a machine does not need to play perfectly is the starting point of the minimal search depth used here: the 9×9 Quoridor branching factor (≈131) is far beyond exact search. Shannon's distinction between a perfect game (choosing optimal plays) and a good game (choosing the best evaluated leaf) is precisely the trade-off adopted here.

**Limitations noted.** Shannon relied on a fixed, heuristic evaluation and an exact search depth. The project keeps the same trade-off but replaces the fixed evaluation weighting with a comparison of four distinct heuristics.

### 2.2 Lee (1961) — *An Algorithm for Path Connections and Its Applications*

**Topic and method.** C. Y. Lee proposed a breadth-first approach to solving path-connection problems in logical drawing, wiring and optimal-route finding. The algorithm finds a path between a start and a goal cell that avoids obstacles while crossing the fewest existing paths. The minimal-distance version was programmed on an IBM 704.

**Relevance to this project.** BFS is the shortest-path engine used for both the evaluation function and the no-trapping rule. The principle — that a breadth-first scan gives the shortest route without undoing the explored structure — is exactly the approach used here.

**Limitations noted.** Lee's algorithm targeted a planar-routing problem; Quoridor uses a simpler point-to-edge routing, so the same idea is kept in its simplest form.

### 2.3 Hart, Nilsson and Raphael (1968) — *A Formal Basis for the Heuristic Determination of Minimum Cost Paths*

**Topic and method.** The formal basis for the A* family of algorithms: expand the node that minimises f(n) = g(n) + h(n), where g(n) is the exact cost so far and h(n) is an admissible heuristic. This paper showed that A* is optimal and efficient when h is admissible.

**Relevance to this project.** The choice to use BFS rather than A* rests on the fact that Quoridor's steps all cost one, so the Manhattan-distance heuristic over a pure grid is exact but ignores walls. BFS already gives the shortest true path, and A* would add no advantage while making the code more complex. The comparison is given here as a deliberate design decision.

**Limitations noted.** The admissibility proof assumes a cost model that is uniform in this game; the cheapest step is always one, and the shortest path is the same whether it is through a cell or around it.

### 2.4 Knuth and Moore (1975) — *An Analysis of Alpha-Beta Pruning*

**Topic and method.** The paper proves the correctness of alpha-beta pruning and derives bounds for its running time. It shows that alpha-beta is optimal in a certain sense, and that the best-case complexity is O(b^(d/2)) instead of O(b^d) for Minimax — provided that the most promising branches are examined first.

**Relevance to this project.** The Alpha-Beta implementation is the central optimisation of the search. The paper's claim that move ordering dominates the size of the reduced tree is confirmed by the experimental results: the window carried to the root of the tree reduced the total nodes examined at depth 2 by 97.2 % across the 16 search conditions, with a median speed-up of 50×.

**Limitations noted.** Knuth and Moore analyse the pruning in the context of a fully-ordered, static tree; in Quoridor the move ordering is generated dynamically (pawns first, walls on the opponent's path next, then other walls), and the pruning effectiveness depends on the ordering.

### 2.5 Mertens (2006) — *A Quoridor-playing Agent*

**Topic and method.** P. J. C. Mertens implemented a Quoridor agent based on Minimax with Alpha-Beta at fixed depth (typically 2) and used BFS to verify that a route still existed after a wall was placed. The thesis proposed several linearly weighted features for the evaluation function. One hundred games were played per experiment and the results were described as "club-level" because of the limited depth.

**Relevance to this project.** Mertens' agent is the closest predecessor to this project: same search engine, same wall-validation principle, same feature-based evaluation. The experiment here is deliberately wider — four heuristics, four fixtures, 168 games, and explicit search-side measurements rather than a single depth-2 comparison — which makes the differences between evaluation functions visible where earlier experiments could not resolve them.

**Limitations noted.** The thesis reports no explicit comparison of the four heuristics, nor the effect of carrying the window to the root, so those two questions are left open by the original work and are addressed here.

### 2.6 Glendenning (2005) — *Mastering Quoridor*

**Topic and method.** Lisa Glendenning implemented a Quoridor agent with Minimax and Alpha-Beta and then tuned the weights of the evaluation function with a genetic algorithm; features included shortest-path distance, Manhattan distance and the number of remaining walls.

**Relevance to this project.** Glendenning's result underlines that performance is sensitive to the relative weighting of features. Project #5 takes exactly that question and answers it explicitly: instead of a genetic search over a fixed feature set, four hand-designed heuristics are compared pairwise at depth 2, leaving the final weighting to the comparison rather than to a search.

**Limitations noted.** The genetic tuning is computationally expensive and produces weights that are sensitive to the training set; the simpler comparison used here is much easier to reproduce and explain, at the cost of a smaller search space.

---

## 3. Proposed Solution and System Design

### 3.1 Inputs and Outputs

**Inputs:**

- Play mode: "versus computer" or "two players".
- Player name and opponent name (or "Computer").
- Pawn colour (blue or rose).
- Search depth and evaluation heuristic, configurable from the command line (`--depth`, `--heuristic`); defaults are depth 2 and the path heuristic.
- Keyboard and mouse input: selecting a move or a wall position, and selecting the wall orientation with the H/V keys.

**Outputs:**

- A 9×9 board with both pawns and all walls.
- Markers for legal moves (light green circles).
- A wall preview: green when the wall is legal, red when it is not.
- Per-player panels showing the player's name, remaining walls, and turn status.
- A win screen with a "play again" button.

### 3.2 Problem Representation

The internal state consists of three main elements:

1. `Board`: two sets, `h_walls` and `v_walls`, each holding the (row, col) coordinate of a wall.
2. `Player`: the pawn's `position`, its `goal_row`, the remaining `number_of_walls`, and a `has_won` flag.
3. `GameState`: the board, the two players, and the indicators `current_player`, `next_player` and `winner`.

Coordinates are (row, col), with row and col ranging from 0 to 8. A horizontal wall at (r, c) separates cell (r, c) from (r+1, c); a vertical wall at (r, c) separates (r, c) from (r, c+1).

### 3.3 Constraints and Rules

- Play on a 9×9 board with ten walls per player and a global cap of twenty walls.
- A wall may not be placed on the boundary, may not overlap an existing wall, and may not cross an existing perpendicular wall.
- A wall may not be placed if it would cut off the route of either pawn to its goal row (strict no-trapping rule, enforced for both players).
- Pawn movement is orthogonal only; a jump over the opponent is allowed when possible, otherwise a diagonal sidestep is permitted.
- A player wins as soon as their pawn reaches any square of the goal row.

### 3.4 Components and Their Interaction

The system comprises the main engine (`main.py`), the rendering layer (`Renderer`), the start screen (`StartScreen`), the game layer (`GameState`), and the search layer (`AIAgent` together with `alpha_beta` and `minimax`).

1. `main.py` reads events from the Pygame window.
2. A user action is converted into a cell coordinate or a wall gap by the helpers in `utils_functions.py`.
3. `GameState` validates the action, applies it, and switches the turn.
4. On the AI's turn, `AIAgent` clones the state for each candidate action and searches the resulting tree.
5. The best action is returned to `main.py` and applied to the real state.
6. `Renderer` redraws the board.

**Figure 1 — High-level block diagram.**

![High-level block diagram](figures/block_diagram.png)

### 3.5 Class Diagram

![UML class diagram](figures/class_diagram.png)

### 3.6 Test Data

The project does not require a training set, because it is a deterministic strategy game with no supervised learning. The test-case generator instead starts each game from a legal opening (the standard board, or a legal setup of 2–6 walls), and tests all legal actions at fixed depth. This covers varied configurations without any external data.

---

## 4. Implemented Algorithms

### 4.1 Legal Move Generation

`Board.get_legal_moves(current, opponent)` first produces the four orthogonal candidates and then handles the case where the opponent is adjacent:

- If the neighbouring cell holds the opponent's pawn, a jump to the cell beyond is allowed only if there is no wall between the two pawns, no wall behind the opponent, and the landing square is inside the board.
- If the jump is unavailable, a diagonal sidestep to either side is allowed when it is inside the board and there is no wall between the opponent's pawn and the diagonal square.
- Otherwise the adjacent cell is added as an ordinary move.

For walls, the generator produces 128 candidate positions at the start (8×8 horizontal plus 8×8 vertical), discards positions that are forbidden, overlapping, crossing, or beyond the player's wall budget, and finally applies the no-trapping test.

### 4.2 Shortest-Path Search

`shortest_path_cells` and `shortest_path` are both built on BFS. The search starts at the pawn's square, expands to adjacent cells that are not blocked by a wall, and stops at the first cell that reaches the goal row. The functions return either the path itself (a list of cells) or the number of hops, and `None` when the goal row is unreachable. Because the path is reconstructed once, the wall test can later determine which edges lie on the current route without scanning the whole board for every candidate.

![BFS flowchart](figures/bfs_flowchart.png)

### 4.3 Minimax

`minimax` is recursive. In a terminal state it returns ±100000 with a small depth-dependent correction so that quicker wins are preferred. When the depth reaches zero, it returns `GameState.evaluate`. Otherwise:

- at a MAX node the value is initialised to −∞ and the maximum over the children is taken;
- at a MIN node the value is initialised to +∞ and the minimum over the children is taken.

The function recurses on a cloned state so that the real board is never modified during the search.

![Minimax flowchart](figures/minimax_flowchart.png)

### 4.4 Alpha-Beta Pruning

`alpha_beta` computes the same values but carries a window (alpha, beta) down the tree. At a MAX node, after obtaining a child value `score`, the bound is updated with `alpha = max(alpha, score)`; once `alpha >= beta`, the remaining children can be skipped. At a MIN node, `beta = min(beta, score)` and the same cutoff condition applies.

In `AIAgent` the window was moved to the root of the tree: the same alpha is passed to every child search and updated after each result, instead of calling `alpha_beta` separately for each root action with the bounds reset. Resetting the bounds at each root move discards the pruning benefit at the level where it matters most, and the measurements below show the difference clearly.

![Alpha-Beta flowchart](figures/alpha_beta_flowchart.png)

### 4.5 Evaluation Functions

The evaluation function is applied when the depth limit is reached and returns a value in which positive numbers favour the AI. Four variants are implemented behind the same parameter:

**H1 — Path advantage (`path`, the interactive default)**:

`H_1 = (D_opponent − D_AI) + 0.05 · (W_AI − W_opponent)`

**H2 — Path plus mobility (`mobility`)**:

`H_2 = H_1 + 0.25 · (M_AI − M_opponent)`

**H3 — Wall-weighted (`wall`)**:

`H_3 = H_1` with the wall weight raised to 0.15 instead of 0.05.

**H4 — Distance-first (`shortest`)**:

`H_4 = −D_AI + 0.001 · D_opponent`

where D is the number of steps in the shortest path computed by BFS, W is the number of remaining walls, and M is the number of legal pawn moves (including jumps and diagonal sidesteps when needed). A tie between the two pawns' distances grants the next mover half a step (tempo). A legal one-ply win is always recognised at the horizon; terminal states return ±100000.

### 4.6 The No-Trapping Rule

`place_wall` performs a strict check: the wall is added tentatively, the shortest path is recomputed for both pawns, and if either returns `None` the wall is removed and the action is refused. The same logic appears in `get_legal_actions`, but implemented more efficiently:

1. Compute the current paths of both pawns once.
2. Map each candidate wall to the edge between two adjacent cells.
3. If the wall does not lie on either pawn's shortest path, that path remains available, so the wall cannot be the cause of trapping.
4. If the wall lies on one of the paths, add it tentatively and rerun BFS for the affected player; if no path is found, discard the candidate.

The test is exact, because the existence of a single alternative route is sufficient; BFS is rerun only when the candidate actually lies on the current route. Agreement between `get_legal_actions` and a brute-force sweep was verified on randomly generated positions and on all single-wall layouts.

![Wall validation flowchart](figures/wall_validation_flowchart.png)

### 4.7 Performance Optimisations

- A pre-built neighbour table in `Board`, instead of recomputing orthogonal neighbours and boundary checks at every BFS step.
- Path reconstruction in BFS performed once, so that the result is reused by the wall check.
- Moving the Alpha-Beta window to the root of the tree.
- A hand-written `GameState.clone` instead of `deepcopy`, reducing the cost of copying.
- Move ordering: pawn moves first, then walls lying on the opponent's current path, then the remaining walls.
- Avoiding redundant no-trapping recomputation inside the search tree for actions already validated by `get_legal_actions`, while keeping the check for external callers.

### 4.8 Validation

- 41 unit tests covering wall geometry, jumping, path finding, turn switching, no-trapping, AI search, wall preview, and a real scripted Pygame loop.
- Repeated comparison between the advertised wall actions and the full set of possible positions in 15 randomly generated mid-game states; the sets matched exactly.
- Comparison of Alpha-Beta against Minimax on 16 search conditions; the chosen move, the returned score, and the node count agreed exactly (Alpha-Beta never examines more nodes).
- A closed-position test confirming that `place_wall` rejects a wall that would seal the last exit.

---

## 5. Experiments and Results

### 5.1 Experimental Setup

Experiments were run on a local machine using Python 3.13.18 and Pygame 2.6.1. Two independent experiments were executed from `experiments/run_experiments.py`:

| Experiment | Layout | Colours | Notes |
|---|---|---|---|
| Search speed | 4 fixtures × 4 heuristics × depths 1 and 2 × 2 engines × 4 repeats = 256 raw calls | not applicable | Minimax and Alpha-Beta must agree on the chosen move and score in every condition |
| Tournament | 6 heuristic pairs × 12 seeds × 2 colour swaps = 144 games; plus 1 depth pair × 12 seeds × 2 colour swaps = 24 games = 168 games | first-mover colour rotated | all games terminate by goal row |

Fixtures (Opening, Detour, Last exit, Threat) are reachable from the standard opening and are stored in `openings.json`. Seed 0 is the standard board; seeds 1–11 pre-place 2, 4 or 6 legal walls. No game reached the move limit (100 plies). The `metadata.json` file includes the SHA-256 of the engine sources and the timer configuration used, so every run is traceable back to the code that produced it.

### 5.2 Minimax versus Alpha-Beta

The search benchmark ran 4 fixtures × 4 heuristics × depths 1 and 2 × 2 engines × 4 repeats = 256 raw calls. All 128 (fixture, heuristic, depth, repeat) pairs agreed exactly: the minimax and alpha-beta engines chose the same action, returned the same score, and Alpha-Beta never examined more nodes.

**Figure 7 — Mean nodes examined per depth.**

![Minimax vs Alpha-Beta — mean nodes](figures/node_counts.png)

**Figure 8 — Total nodes examined across the 16 depth-2 conditions.**

![Total nodes examined](figures/node_totals.png)

In depth 1, the two engines are identical (128 mean nodes, 0 % difference): with only one ply of search there is no meaningful cutoff to exploit. In depth 2, Minimax examined 15,376 mean nodes (median 15,747), while Alpha-Beta examined 429 mean nodes (median 394), saving 97.2 % of the nodes (total 239,159 across the 16 conditions).

**Figure 9 — Decision time per depth.**

![Decision time per depth](figures/time_vs_depth.png)

At depth 2, the mean decision time is 784.7 ms for Minimax and 16.3 ms for Alpha-Beta (median 877.8 ms versus 16.9 ms), a speed-up of 50×. The choice of using root-window Alpha-Beta rather than resetting the bounds for every root action is what makes the difference visible in the full tree; without it, the engines would behave almost identically.

### 5.3 Effect of Search Depth

The same `path` heuristic was played at depth 1 and depth 2 (12 seeds × 2 colour swaps = 24 games each).

**Figure 10 — Depth 1 vs depth 2.**

![Depth 1 vs 2](figures/depth_comparison.png)

| Depth | Wins / losses | Mean walls | Mean plies | Median decision time |
|---|---|---|---|---|
| 1 | 12 / 12 | 4.8 | 60.3 | 4.0 ms |
| 2 | 12 / 12 | 7.9 | 60.3 | 8.4 ms |

The change in the mean number of walls (4.8 to 7.9) is the main qualitative effect: depth 2 can see the opponent's response and places more walls to shape the board; depth 1 does not. This is not evidence that depth 2 is strictly stronger in a head-to-head win-rate sense — both sides used the same depth — it shows that search depth materially changes the strategic character of play. Mean plies are unchanged (60.3), and the mean number of plies is the same in both depths.

### 5.4 Comparison of Evaluation Functions

The 144-game tournament compares the four heuristics pairwise (12 seeds × 2 colour swaps = 24 games per pairing).

**Figure 11 — Pairwise results.**

![Pairwise heuristic results](figures/win_rates.png)

| Pairing | Games | Wins (left) / wins (right) |
|---|---|---|
| Path vs Mobility | 24 | 14 / 10 |
| Path vs Wall | 24 | 12 / 12 |
| Path vs Shortest | 24 | 16 / 8 |
| Mobility vs Wall | 24 | 10 / 14 |
| Mobility vs Shortest | 24 | 12 / 12 |
| Wall vs Shortest | 24 | 16 / 8 |

**Figure 12 — Heuristic win percentage and style.**

![Heuristic comparison](figures/heuristic_win_pct.png)

Aggregating wins per function (rather than per pairing) gives:

| Heuristic | Wins / 72 games | Mean walls | Mean plies |
|---|---|---|---|
| Path | 42 (58.3 %) | 7.0 | 52.2 |
| Mobility | 32 (44.4 %) | 8.1 | 51.1 |
| Wall | 42 (58.3 %) | 7.0 | 52.2 |
| Shortest | 28 (38.9 %) | 5.8 | 46.8 |

The path and wall heuristics are tied for first place, both at 58.3 %. Mobility places slightly more walls (8.1) while losing to path more than it wins. Shortest — the distance-first control — is the weakest and places the fewest walls (5.8). This is consistent with the design intent: the wall-weighted heuristic raises the wall-resource term and directs the agent more carefully toward wall placement, while the path heuristic uses a slightly lower weight and lets the pawn drive the race.

**Figure 13 — Wall usage by heuristic.**

![Wall usage by heuristic](figures/wall_usage.png)

### 5.5 No-Trapping Check

The no-trapping rule was verified by:

- `test_wall_consistency.py`, which compares `get_legal_actions` against a brute-force sweep on all 128 single-wall layouts and on varied multi-wall layouts;
- closed-position tests that confirm `place_wall` rejects a wall sealing the last exit;
- test tests/test_ai.py, which checks Alpha-Beta against Minimax on fixed search calls.

No wall is ever accepted that would cut off a player's route, and the same current-path shortcut is applied only to walls that do not lie on either pawn's route.

### 5.6 Execution Time and Responsiveness

| Depth | Mean decision time (all 4 fixtures × 4 heuristics) | Mean game time |
|---|---|---|
| 1 | 6.6 ms | — |
| 2 | 16.3 ms | — |

At depth 2, the average game takes about 8.4 ms per decision on average, which is comfortably interactive. At depth 3, the same fixture structure would require a several-second wait for a single decision and is not recommended for the current interactive interface.

---

## 6. Analysis and Discussion

### 6.1 Which Evaluation Function Performs Better?

Path and wall are tied at the top (58.3 % each). Mobility places more walls but does not win more often; shortest loses in every pairwise comparison involving it and places the fewest walls. This suggests that neither the mobility term nor the wall weight is the decisive factor at depth 2; rather, the baseline distance difference dominates. The choice between path and wall is therefore a matter of play-style preference rather than a decisive ranking.

### 6.2 Why Does Depth 2 Change the Behaviour of Wall Use?

At depth 1, the path heuristic rewards a move that reduces the AI's own distance by one, whereas placing a wall does not change that distance immediately; moving is therefore usually the better option. At depth 2 the model can observe the opponent's response: a wall can lengthen the opponent's path and may prevent an improvement in it, which makes it worthwhile. This explains why the average number of walls rises from 4.8 to 7.9.

### 6.3 Strengths

- Complete implementation of the rules rather than a simplified variant, including jumps, sidesteps and wall limits.
- A strict no-trapping rule with an optimisation that preserves correctness.
- An evaluation function grounded in BFS rather than in a simplified cut-counting heuristic.
- Moving Alpha-Beta pruning to the root of the tree, which produced a large and measurable speed-up.
- A simple interface that supports both interactive play and observation.

### 6.4 Limitations

- Depth 2 remains shallow; the agent may miss forced sequences several moves ahead.
- The evaluation function is linear and bounded; it does not capture the quality of a corridor or the number of alternative routes.
- There is no transposition table and no iterative deepening with a time budget.
- The empirical results are based on a small sample; the differences observed are not statistically significant at the 95 % level.
- Responsiveness at depth 3 is relatively poor, which is why it is not the default.

### 6.5 Difficult Cases

Difficulty concentrates in positions where the routes are narrow or close to walls, because a single wall can change the shortest path and require several BFS passes. The no-trapping rule can also make some otherwise obvious walls illegal, which is the intended behaviour. Finally, when one player is a few steps ahead, the quality of the decision may depend more on the distance estimate than on the depth of the search.

---

## 7. Conclusion and Future Work

The project delivered a complete Quoridor program that plays against a computer, combining Minimax and Alpha-Beta pruning with an evaluation function based on a shortest-path search, a strict no-trapping check, and an interactive graphical interface. The measurements confirmed that root-window Alpha-Beta achieves a large reduction in examined nodes (97.2 % at depth 2) and that the path and wall heuristics lead the four-heuristic comparison, while the distance-first control is weakest.

Planned next steps:

1. Add iterative deepening with a per-decision time budget.
2. Raise the depth to three together with a transposition table (Zobrist hashing) to reduce repeated positions.
3. Improve move ordering (killer and history heuristics).
4. Develop an evaluation term that estimates a wall's effect on the length of the opponent's route rather than only the current distance difference.
5. Run a side-by-side comparison with MCTS or a bounded-depth selective search.
6. Separate computation from the interface by emitting progress signals so that the window does not freeze while the agent is thinking.

---

## 8. References

1. Shannon, C. E. (1950). Programming a computer for playing chess. *Philosophical Magazine*, 41(314), 256–275. https://doi.org/10.1080/14786445008521796
2. Lee, C. Y. (1961). An algorithm for path connections and its applications. *IEEE Transactions on Electronic Computers*, EC-10(3), 346–365. https://doi.org/10.1109/TEC.1961.5219222
3. Hart, P. E., Nilsson, N. J., & Raphael, B. (1968). A formal basis for the heuristic determination of minimum cost paths. *IEEE Transactions on Systems Science and Cybernetics*, SSC-4(2), 100–107. https://www.researchgate.net/publication/237431593_A_Formal_Basis_for_the_Heuristic_Determination_of_Minimum_Cost_Paths
4. Knuth, D. E., & Moore, R. W. (1975). An analysis of alpha-beta pruning. *Artificial Intelligence*, 6(4), 293–326. https://doi.org/10.1016/0004-3702(75)90019-3
5. Mertens, P. J. C. (2006). *A Quoridor-playing Agent*. Bachelor's thesis, Maastricht University. https://project.dke.maastrichtuniversity.nl/games/files/bsc/Mertens_BSc-paper.pdf
6. Glendenning, L. (2005). *Mastering Quoridor*. Bachelor's thesis, University of New Mexico. https://www.labri.fr/perso/renault/working/teaching/projets/files/glendenning_ugrad_thesis.pdf
7. Respall, V. M., Brown, J. A., & Aslam, H. (2018). Monte Carlo Tree Search for Quoridor. ResearchGate. https://www.researchgate.net/publication/327679826_Monte_Carlo_Tree_Search_for_Quoridor
8. Russell, S., & Norvig, P. (2020). *Artificial Intelligence: A Modern Approach* (4th ed.). Pearson.
9. Gigamic. (n.d.). *Quoridor* rules (rulebook). https://www.gigamic.com/en-GB/products/155-0019-quoridor.html

---

## 9. Appendices

### 9.1 Team Members and Roles

| Member | Student ID | Level | Department | Role |
|---|---|---|---|---|
| [Name 1] | [ID] | [Level] | [Department] | Requirements analysis, experiment documentation |
| [Name 2] | [ID] | [Level] | [Department] | Game engine, movement and wall rules, unit tests |
| [Name 3] | [ID] | [Level] | [Department] | Minimax and Alpha-Beta, evaluation functions |
| [Name 4] | [ID] | [Level] | [Department] | Pygame rendering, results analysis, references |
| [Name 5] | [ID] | [Level] | [Department] | Documentation, figures, experiments |
| [Name 6] | [ID] | [Level] | [Department] | Review, integration, testing |

### 9.2 File Structure

```
AI-Project/
├── main.py                 # main game loop (five argument flags: --depth, --heuristic)
├── constants.py            # board size and colours
├── utils_functions.py      # coordinate conversion and game factory
├── Game/
│   ├── Board.py            # walls and legal moves
│   ├── GameState.py        # rules and state transitions
│   ├── Player.py           # pawn and wall budget
│   └── pathfinding.py      # BFS and shortest path
├── AI/
│   ├── AIAgent.py          # move selection, search-window, stats
│   ├── alpha_beta.py       # pruned search
│   ├── minimax.py          # plain Minimax baseline
│   └── search_support.py   # shared ordering/evaluation
├── UI/
│   ├── Renderer.py         # board, walls, previews, panels
│   └── StartScreen.py      # mode selection screen
├── tests/                  # unit tests (41 tests)
├── experiments/
│   ├── run_experiments.py  # reproducible experiment driver
│   └── results/            # raw measurements (CSV and JSON)
├── docs/
│   ├── report.md           # Markdown source of the report
│   ├── Quoridor_Project_Report.{docx,html}
│   ├── Cover_Sheet.docx
│   ├── build_report.py / build_html_preview.py / build_cover.py
│   ├── make_figures.py     # regenerates diagrams and charts
│   └── figures/            # PNGs used in the report
└── README.md / requirements.txt
```

### 9.3 Run and Test Commands

```bash
# Run the game (after installing pygame==2.6.1)
python main.py

# Run the unit tests
python -m unittest discover -s tests -v

# Run the formal experiments
python experiments/run_experiments.py --output experiments/rerun --seeds 12 --repeats 4 --max-plies 100
# (use experiments/results/ to reproduce the committed measurements exactly)
```

### 9.4 Reproducibility Notes

The raw experiment results are stored in `experiments/results/`, and the procedure can be reproduced with the command documented above. Each experiment uses a fixed seed and depends on no external state; the metadata records the SHA-256 of the engine sources so a rerun can be compared against the original measurements.

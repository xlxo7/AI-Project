## Executive Summary

This report documents the design and implementation of an intelligent Quoridor player written in Python. The agent combines the Minimax algorithm with Alpha-Beta pruning and an evaluation function that blends a shortest-path search for both pawns with a correction for remaining wall resources. The system ships with a Pygame graphical interface that supports playing against the computer or between two human players, highlights legal moves, previews walls before they are placed, and detects the winner.

Correctness of the game rules was verified with a unit-test suite, after which AI-versus-AI experiments were run at a fixed search depth: 36 games for the heuristic comparison, plus a separate experiment measuring the effect of search depth. The results show that searching two plies changes player behaviour in a visible way (the agent starts placing walls), and that Alpha-Beta pruning reduces the number of examined nodes dramatically once the search window is carried to the root of the tree. The comparison of three evaluation functions found a small advantage for "shortest path + mobility", a difference that lies within the experimental margin given the sample size.

---

## 1. Introduction and Project Overview

### 1.1 Project Idea and Problem Statement

Quoridor is an abstract two-player strategy game played on a 9×9 square board. Each player controls a pawn that starts in the centre of one edge and aims to reach any square of the opposite row. Players alternate turns; on each turn a player may either move their pawn one square orthogonally or place a wall spanning the shared edge of two adjacent cells. A player may not use the opponent's wall to cut off their own pawn. Each player begins with ten walls, and the goal is to reach the goal row before the opponent.

The difficulty of the game is twofold. The pawn needs a short route, while a player can reshape the geometry of the board by placing walls. The number of available actions early in the game is roughly 131 (three pawn moves and 128 wall positions), which is larger than the number of legal moves in middlegame chess; a complete search is therefore infeasible, and the design must rely on depth-limited search with an evaluation function that estimates each player's advantage.

### 1.2 Objectives and Significance

The project aims at a player that is strong enough to be genuinely useful in interactive play, not merely a theoretical implementation of search. The assignment therefore required answers to practical questions:

1. How should a game state be represented so that legal actions can be generated efficiently?
2. How should Minimax be applied to two very different kinds of action: pawn moves and wall placements?
3. How should an evaluation function be designed so that it relies on a shortest-path search rather than on counting cuts alone?
4. How can the system guarantee that no wall ever cuts off a player's route to the goal row (a strict "no trapping" rule)?
5. How should the game be presented so that decisions remain legible to the user?

The game is a suitable setting for applied study because its rules are relatively simple, yet it exhibits edge cases such as jumps, diagonal sidesteps, and incomplete search horizons.

### 1.3 Core Features

The implemented system provides:

- A start screen offering two modes (versus computer or two players), name fields, and a pawn-colour choice.
- An interactive board that highlights the legal moves for the side to move.
- A wall preview: hovering over a gap colours it green when the wall is legal and red when it is not.
- Automatic AI play on the computer's turn, with a search depth configurable in the code (`depth`, default 2).
- A winner screen with a restart button.
- Full support for the jump rule, the diagonal sidestep fallback, and the no-trapping check.

### 1.4 Related Applications

Several implementations and web services exist for Quoridor:

- Online platforms such as Board Game Arena and Quoridor.com, which provide multiplayer play and lightweight computation.
- Research agents such as the client by Mertens (2006) and the work by Glendenning (2002), both of which used depth-limited Minimax with linear evaluation functions.
- Agents built on Monte Carlo Tree Search, such as Respall et al. (2018), which base decisions on sampled playouts rather than a systematic search.

This project differs from those applications in three respects: it emphasises a transparent, rule-faithful reference implementation; it compares several evaluation functions explicitly; and it keeps the computational cost low enough to run interactively without a server.

---

## 2. Literature Review

### 2.1 Foundations of Minimax and Alpha-Beta

The idea of choosing a move rests on the assumption that the opponent also plays optimally within the model of the game. Minimax builds a tree of available moves from the current state, evaluates the leaves with an approximate function, and propagates values upward: a max node takes the largest child value, a min node the smallest. At the frontier an evaluation value is used because the tree cannot be expanded in full.

Alpha-Beta is an optimisation of Minimax that preserves the same resulting value while avoiding the examination of some subtrees. At a MAX node, once a successor exceeds the current alpha bound, the remaining siblings cannot improve the decision and may be skipped; at a MIN node, once a successor falls below beta, the remaining siblings can likewise be skipped. The classical analysis gives a best-case complexity of O(b^(d/2)) instead of O(b^d) for Minimax, while actual performance depends heavily on move ordering.

### 2.2 Quoridor Agents in Prior Work

**Mertens (2006)**, in "A Quoridor-playing Agent", applied Minimax at a fixed depth (typically 2) together with Alpha-Beta pruning, and used Breadth-First Search to verify that a route still existed after a wall was placed. The thesis also proposed several linearly weighted evaluation features. One hundred games were played per experiment, and the results were described as "club-level" because of the limited depth — a description that matches our observation that two plies change behaviour noticeably but do not amount to a deep search.

**Glendenning (2002)**, in "Mastering Quoridor", used Minimax with Alpha-Beta pruning and then tuned the weights of the evaluation function with a genetic algorithm, using features that included shortest-path distance, Manhattan distance, and the number of remaining walls. The work underlines how sensitive performance is to the relative weighting of features, which is precisely the question we revisited when comparing H1, H2 and H3.

**Eizagirre (2018)**, in "Quoridor, a board game AI", discussed Minimax and Alpha-Beta together with A* for computing the shortest route, and treated the difference in path lengths as the central signal while giving wall resources a secondary role. This design is close to ours, but the report does not offer a separate comparison of several evaluation functions.

**Respall, Brown and Aslam (2018)**, in "Monte Carlo Tree Search for Quoridor", compared MCTS against search-based agents. MCTS is a powerful tool for games with large branching factors; however, this project's focus on Minimax and Alpha-Beta places a direct MCTS comparison outside the scope of the implementation, and we therefore mention it only as future work.

### 2.3 Shortest-Path Search

Because the Quoridor board is unweighted, a shortest-path length is a direct measure of proximity to victory. Earlier work used either BFS or A*; since every step costs one, BFS is sufficient and simpler. We chose BFS with path reconstruction so that the resulting path could later be reused by the wall-legality test, avoiding a full sweep for every wall candidate. A Manhattan-distance heuristic was deliberately not used as the primary signal, because it ignores walls.

### 2.4 The Gap This Project Addresses

The practical contribution lies in combining three elements: (1) a strict implementation of the no-trapping rule backed by an efficient path search, (2) a separate comparison of a path-based evaluation function against one that additionally accounts for mobility, and (3) a measurement of the effect of moving the Alpha-Beta window to the root of the tree instead of resetting it for every root move.

---

## 3. Proposed Solution and System Design

### 3.1 Inputs and Outputs

**Inputs:**

- Play mode: "versus computer" or "two players".
- Player name and opponent name (or "Computer").
- Pawn colour (blue or rose).
- Search depth `depth` set in the code (default 2).
- Mouse and keyboard input: selecting a move or a wall position, and choosing wall orientation with the H/V keys.

**Outputs:**

- A 9×9 board with both pawns and all walls.
- Markers for legal moves (light green circles).
- A wall preview: green when the wall is legal, red when it is not.
- Per-player panels showing the player's name, remaining walls, and turn status.
- A win screen with a "play again" button.

### 3.2 Problem Representation

The internal state consists of three main elements:

1. `Board`: two sets, `h_walls` and `v_walls`, each holding the (row, col) coordinate of a wall. The board does not store a raster image of the wall; the orientation is implicit in the set it belongs to.
2. `Player`: the pawn's `position`, its `goal_row`, the remaining `number_of_walls`, and a `has_won` flag.
3. `GameState`: the board, the two players, and the indicators `current_player`, `next_player` and `winner`.

Coordinates are (row, col), with row and col ranging from 0 to 8. A horizontal wall at (r, c) separates cell (r, c) from (r+1, c); a vertical wall at (r, c) separates (r, c) from (r, c+1). This representation keeps move and wall checks consistent and easy to audit.

### 3.3 Constraints and Rules

The following rules are enforced:

- Play on a 9×9 board with ten walls per player and a global cap of twenty walls.
- A wall may not be placed on the board boundary, may not overlap an existing wall, and may not cross an existing perpendicular wall.
- A wall may not be placed if it would cut off the route of either pawn to its goal row.
- Pawn movement is orthogonal only; a jump over the opponent is allowed when possible, otherwise a diagonal sidestep is permitted.
- A player wins as soon as either pawn reaches any square of the goal row.

### 3.4 Components and Their Interaction

The system comprises the main engine (`main.py`), the rendering layer (`Renderer`), the start screen (`StartScreen`), the game layer (`GameState`), and the search layer (`AIAgent` together with `alpha_beta`). The interaction proceeds as follows:

1. `main.py` reads events from the Pygame window.
2. A user action is converted into a cell coordinate or a wall gap by the helpers in `utils_functions.py`.
3. `GameState` validates the action, applies it, and switches the turn.
4. On the AI's turn, `AIAgent` clones the state for each candidate action and searches the resulting tree.
5. The best action is returned to `main.py` and applied to the real state.
6. `Renderer` redraws the board.

**Figure 1 — High-level block diagram.** The data flow from user input to the game state, then to the action generator, the search, the legality checker, and finally the renderer.

![High-level block diagram](figures/block_diagram.png)

### 3.5 Class Diagram

The diagram below summarises the main class relationships. `GameState` owns a `Board` and two `Player` objects; `AIAgent` uses `GameState` for search without mutating it; `Renderer` reads the state in order to draw it.

**Figure 2 — UML class diagram.**

![UML class diagram](figures/class_diagram.png)

### 3.6 Test Data

The project does not require a training set, because it is a deterministic strategy game with no supervised learning. The assignment explicitly noted that game projects do not need a training dataset, but that they must handle varied inputs rather than a single fixed example. We therefore designed a test-case generator: each game starts from the standard position and receives a fixed number of random legal walls (two by default) before the first move. This changes the geometric shape of the board and tests whether the agent copes with positions that are not mirror images of each other, without any learning from external data.

---

## 4. Implemented Algorithms

### 4.1 Legal Move Generation

`Board.get_legal_moves(current, opponent)` first produces the four orthogonal candidates and then handles the case where the opponent is adjacent:

- If the neighbouring cell holds the opponent's pawn, a jump to the cell beyond is allowed only if there is no wall between the two pawns, no wall behind the opponent, and the landing square is inside the board.
- If the jump is unavailable, a diagonal sidestep to either side is allowed when it is inside the board and there is no wall between the opponent's pawn and the diagonal square.
- Otherwise the adjacent cell is added as an ordinary move.

For walls, the generator produces 128 candidate positions at the start (8×8 horizontal plus 8×8 vertical), discards positions that are forbidden, overlapping, crossing, or beyond the player's wall budget, and finally applies the no-trapping test.

### 4.2 Minimax

`minimax` is recursive. In a terminal state (a winner), it returns ±100000 with a small depth-dependent correction so that quicker wins are preferred. When the depth reaches zero, it returns `GameState.evaluate`. Otherwise:

- at a MAX node (the AI's turn) the value is initialised to −∞ and the maximum over the children is taken;
- at a MIN node (the opponent's turn) the value is initialised to +∞ and the minimum over the children is taken.

The function recurses on a cloned state so that the real board is never modified during the search.

### 4.3 Alpha-Beta Pruning

`alpha_beta` computes the same values but carries a window `(alpha, beta)` down the tree. At a MAX node, after obtaining a child value `score`, the bound is updated with `alpha = max(alpha, score)`; once `alpha >= beta`, the remaining children are assumed unable to change the decision and the branch is cut. At a MIN node, `beta = min(beta, score)` and the same cutoff condition applies.

In `AIAgent` the search window was moved to the root of the tree: instead of calling `alpha_beta` separately for each root move with the bounds reset, the current alpha is passed to every child search and updated after each result. Resetting the bounds at each root move would discard the pruning benefit at the level where it matters most, and the measurements below show the difference clearly.

### 4.4 Evaluation Functions

The evaluation function is applied once the depth limit is reached and returns a value in which positive numbers favour the AI. Three variants were implemented behind the same parameter:

**H1 — Path advantage:**

`H_1 = (D_opponent − D_AI) + 0.05 · (W_AI − W_opponent)`

where D is the number of steps in the shortest path from the pawn to its goal row, computed by BFS, and W is the number of remaining walls. The sign of the distance difference reflects which side has the shorter route; the 0.05 weight on walls is a small correction that discourages spending the whole wall budget early.

**H2 — Path plus mobility:**

`H_2 = H_1 + 0.25 · (M_AI − M_opponent)`

where M is the number of legal pawn moves (including jumps and diagonal sidesteps when needed). This feature captures tempo: having more options gives the player greater flexibility to react to the opponent's changes, particularly in the late game.

**H3 — Wall-weighted:**

`H_3 = (D_opponent − D_AI) + 0.15 · (W_AI − W_opponent)`

The wall weight was doubled to 0.15 to test the sensitivity of the evaluation to this feature; the intention is not to claim that H3 is necessarily better.

**H4 — Strict shortest-path mode (interactive play):**

This variant is used by the game when it is played against the computer. It returns the negative of the AI's own shortest-path length (so every step saved increases the value), with a very small coefficient on the opponent's distance used only to break ties between routes of equal length. The effect is that the pawn follows the route that minimises its own distance and avoids side detours unless they are exactly as long; the opponent's reply is still searched, so a shorter route that walks into an imminent capture is not automatically preferred when both routes have the same length. The tournament in Section 5.4 compared H1, H2 and H3; H4 was not part of that comparison because its purpose is playability rather than feature weighting.

### 4.5 Shortest-Path Search

`shortest_path_cells` and `shortest_path` are both built on BFS. The search starts at the pawn's square, expands to adjacent cells that are not blocked by a wall, and stops at the first cell that reaches the goal row. The functions return either the path itself (a list of cells) or the number of hops, and `None` when the goal row is unreachable. Because the path is reconstructed once, the wall test can later determine which edges lie on the current route without scanning the whole board for every candidate.

### 4.6 The No-Trapping Rule

`place_wall` performs a strict check: the wall is added tentatively, the shortest path is recomputed for both pawns, and if either returns `None` the wall is removed and the action is refused. The same logic appears in `get_legal_actions`, but implemented more efficiently:

1. Compute the current paths of both pawns once.
2. Map each candidate wall to the edge between two adjacent cells.
3. If the wall does not lie on either pawn's shortest path, that path remains available, so the wall cannot be the cause of trapping.
4. If the wall lies on one of the paths, add it tentatively and rerun BFS for the affected player; if no path is found, discard the candidate.

The test is exact, because the existence of a single alternative route is sufficient; BFS is rerun only when the candidate actually lies on the current route. Agreement between `get_legal_actions` and a brute-force sweep was verified on randomly generated positions.

### 4.7 Performance Optimisations

- A pre-built neighbour table in `Board`, instead of recomputing orthogonal neighbours and boundary checks at every BFS step.
- Path reconstruction in BFS performed once, so that the result is reused by the wall check.
- Moving the Alpha-Beta window to the root of the tree.
- A hand-written `GameState.clone` instead of `deepcopy`, reducing the cost of copying.
- Move ordering: pawn moves first, then walls lying on the opponent's current path, then the remaining walls.
- Avoiding redundant no-trapping recomputation inside the search tree for actions already validated by `get_legal_actions`, while keeping the check for external callers.

### 4.8 Algorithm Flowcharts

**Figure 3 — Minimax flowchart.** Terminal check, depth check, action generation, MAX/MIN alternation, and return of the best value.

![Minimax flowchart](figures/minimax_flowchart.png)

**Figure 4 — Alpha-Beta flowchart.** Initialisation of alpha and beta, updates at the MAX and MIN nodes, and the pruning condition `alpha >= beta`.

![Alpha-Beta flowchart](figures/alpha_beta_flowchart.png)

**Figure 5 — Wall validation flowchart.** Starting from a wall candidate, the procedure passes the boundary, overlap, crossing and wall-budget checks, then adds the wall tentatively and runs BFS for both players before either keeping or reverting it.

![Wall validation flowchart](figures/wall_validation_flowchart.png)

### 4.9 Validation

- 18 unit tests covering wall geometry, jumping, path finding, turn switching, and the no-trapping rule.
- Repeated comparison between the advertised wall actions and the full set of possible positions in 15 randomly generated mid-game states; the sets matched exactly.
- Comparison of Alpha-Beta against Minimax on a single isolated level, and agreement of the chosen move at search depth 2.
- A closed-position test confirming that `place_wall` rejects a wall that would seal the last exit.

---

## 5. Experiments and Results

### 5.1 Experimental Setup

Experiments were run on a local machine using Python 3.11 and Pygame 2.6.1, with a fixed search depth of 2 for the evaluation-function experiments and timing measured with the process's internal clock. Generation is deterministic: each game uses a specified random seed, two legal random walls are placed at the start, and both players then play deterministically according to their evaluation function. There is no randomness inside the search itself, so the same seed reproduces the same game.

Three pairings were evaluated: (H1, H2), (H1, H3) and (H2, H3). For each pairing six seeds were used, and within each seed the colours of the two players were swapped to balance the colour advantage, giving twelve games per pairing and 36 games in total. No player won before 100 moves, and no game ended in a draw.

### 5.2 Minimax versus Alpha-Beta

Node counts and execution times were measured on a single opening position by instrumenting both functions around their recursive calls, using the same window. The results are:

| Depth | Minimax: nodes / time | Alpha-Beta: nodes / time |
|---|---|---|
| 1 | 131 nodes / 0.016 s | 131 nodes / 0.016 s |
| 2 | 16,811 nodes / 1.93 s | 1,023 nodes / 0.23 s |

**Figure 6 — Node-count comparison.** On a logarithmic scale, the difference between the two algorithms at depth 2; they coincide at depth 1 because no meaningful cutoff is available yet.

![Node-count comparison](figures/node_counts.png)

At depth 1 there is no effective pruning because each child leads to a distinct value range; at depth 2, carrying the window to the root reduced the node count by more than 90 %, roughly sixteen times fewer than Minimax. Execution time fell from 1.93 s to 0.23 s, reflecting both the smaller node count and the per-call overhead. The result agrees with the theoretical analysis: the effectiveness of Alpha-Beta depends on move ordering, and since moves and strategically important walls are placed first, the reduction was substantial.

### 5.3 Effect of Search Depth

The same test was repeated with H1 only, at depths 1 and 2, over six seeds:

| Depth | Result | Mean moves | Mean walls | Mean game time | Mean decision time |
|---|---|---|---|---|---|
| 1 | Player 2 won 6/6 | 14 | 0 | 0.142 s | 0.010 s |
| 2 | Player 1 won 6/6 | 19 | 2 | 1.55 s | 0.082 s |

This change is not evidence that depth 2 is strictly stronger, since both sides used the same depth; it shows that search depth alters the strategic character of play. At depth 1 the evaluation tends to favour the move that reduces the AI's own distance by one, whereas placing a wall does not immediately change that distance, so moving is usually preferred. At depth 2 the model can see the opponent's reply: a wall can lengthen the opponent's path and, in some cases, prevent an improvement in it, which makes wall placement worthwhile. This explains why the number of walls rises from zero to a mean of two per game. Decision time increased by a factor of more than eight between the two depths.

### 5.4 Comparison of Evaluation Functions

The 36-game results were:

| Pairing | Games | Wins | Draws | Mean moves | Mean walls |
|---|---|---|---|---|---|
| H1 vs H2 | 12 | 5 for H1, 7 for H2 | 0 | 25.1 | 5.1 |
| H1 vs H3 | 12 | 6 for H1, 6 for H3 | 0 | 19.0 | 2.0 |
| H2 vs H3 | 12 | 7 for H2, 5 for H3 | 0 | 25.1 | 5.1 |

**Figure 7 — Pairwise comparison results.** Win counts for each pairing, twelve games per pairing.

![Pairwise comparison results](figures/win_rates.png)

Aggregating wins per function (rather than per pairing) gives H2 14 wins out of 24 games (58.3 %), while H1 and H3 each reached 11 wins (45.8 %). This aggregation is not a clean comparison because each function faced a different opponent; the pairwise table therefore remains the primary reference.

H2 showed a mild tendency toward flexible play: in H1-versus-H2 games the mean number of walls rose to 5.1 per game, compared with 2.0 in H1-versus-H3 games. The direct H1-versus-H2 margin (5 versus 7) is small and should be read as within the experimental error, since the sample is limited and the games are deterministic.

### 5.5 No-Trapping Check

A test was run on ten randomly generated positions: in each position every geometrically possible wall location was applied to the actual model and the result was compared with the advertised action list. The lists matched in every case, and no wall was found to cut off a route. This confirms that the "check the path first" optimisation did not add spurious constraints or remove legal actions.

In open positions the rule is rarely triggered, so an artificial position was also constructed in which one wall would seal the pawn's last exit; the system rejected it. This demonstrates that the check is logical rather than merely geometric.

### 5.6 Execution Time and Responsiveness

Users are likely to notice that depth-2 play responds promptly, while raising the depth to three should not be attempted without accepting a longer wait. The measured figures are:

- Depth 1: about 0.01 s per decision and 0.14 s for a complete game.
- Depth 2: about 0.08 s per decision and 1.5–2.5 s for a complete game.
- Depth 3: about 7.8 s for a single decision in a standard opening position (not recommended for the current interactive interface).

Total game time depends on the number of moves, which was 19–25 in the experiments, so a full game at depth 2 takes a few seconds.

**Figure 8 — Decision time across depths.** The scale is logarithmic because the growth is exponential.

![Decision time across depths](figures/time_vs_depth.png)

**Figure 9 — Mean number of walls placed per game, by evaluation function.** H2 shows a higher wall usage, consistent with the additional mobility term.

![Wall usage by heuristic](figures/wall_usage.png)

---

## 6. Analysis and Discussion

### 6.1 Which Evaluation Function Performs Better?

The results indicate a small advantage for H2 (path plus mobility), although the margin over H1 is not large. Mobility can be interpreted as adding a useful signal in the middle game, when several routes remain open; H3, by contrast, increased the wall weight substantially and tended to focus on defence, which is consistent with the lower mean number of walls in H1-versus-H3 games (2.0 versus 5.1). We cannot claim statistical significance: a sample of 36 games is not sufficient to resolve differences of this size.

### 6.2 Why Does the Player Start Placing Walls at Depth 2?

At depth 1, the H1 value rewards a move that reduces the AI's own distance by one, whereas placing a wall does not change that distance immediately; moving is therefore usually the better option. At depth 2 the model can observe the opponent's response: a wall can lengthen the opponent's path and may prevent an improvement in it, which makes it worthwhile. This explains why the average number of walls rises from zero to a mean of two per game.

### 6.3 Strengths

- Complete implementation of the rules rather than a simplified variant, including jumps, sidesteps and wall limits.
- A strict no-trapping rule with an optimisation that preserves correctness.
- An evaluation function grounded in BFS rather than in a simplified cut-counting heuristic.
- Moving Alpha-Beta pruning to the root, which produced a large and measurable speed-up.
- A simple interface that supports both interactive play and observation.

### 6.4 Limitations

- Depth 2 remains shallow; the agent may miss forced sequences several moves ahead.
- The evaluation function is linear and bounded; it does not capture the quality of a corridor or the number of alternative routes.
- There is no transposition table and no iterative deepening with a time budget.
- The empirical results are based on a small sample; the differences observed are not statistically significant.
- Responsiveness at depth 3 is relatively poor, which is why it is not the default.

### 6.5 Difficult Cases

Difficulty concentrates in positions where the routes are narrow or close to walls, because a single wall can change the shortest path and require several BFS passes. The no-trapping rule can also make some otherwise obvious walls illegal, which is the intended behaviour. Finally, when one player is a few steps ahead, the quality of the decision may depend more on the distance estimate than on the depth of the search.

---

## 7. Conclusion and Future Work

The project delivered a complete Quoridor program that plays against a computer, combining Minimax and Alpha-Beta pruning with an evaluation function based on a shortest-path search, a strict no-trapping check, and an interactive graphical interface. The results showed that the system applies the rules consistently, that Alpha-Beta achieves a large reduction in examined nodes when the window is carried to the root, and that the mobility-based evaluation function performs marginally better in the small experiments.

Planned next steps:

1. Add iterative deepening with a per-decision time budget.
2. Raise the depth to three together with a transposition table (Zobrist hashing) to reduce repeated positions.
3. Improve move ordering (killer and history heuristics).
4. Develop an evaluation term that estimates a wall's effect on the length of the opponent's route rather than only the current distance difference.
5. Run a side-by-side comparison with MCTS or a bounded-depth selective search.
6. Separate computation from the interface by emitting progress signals so that the window does not freeze while the agent is thinking.

---

## 8. References

1. Mertens, P. J. C. (2006). *A Quoridor-playing Agent*. Bachelor's thesis, Maastricht University. https://project.dke.maastrichtuniversity.nl/games/files/bsc/Mertens_BSc-paper.pdf
2. Glendenning, L. (2002). *Mastering Quoridor*. Undergraduate thesis, Université de Rennes 1. https://www.labri.fr/perso/renault/working/teaching/projets/files/glendenning_ugrad_thesis.pdf
3. Eizagirre, I. (2018). *Quoridor, a board game AI*. https://ikereizagirre.wordpress.com/wp-content/uploads/2018/03/quoridor-a-board-game-ai.pdf
4. Respall, V. M., Brown, J. A., & Aslam, H. (2018). *Monte Carlo Tree Search for Quoridor*. ResearchGate. https://www.researchgate.net/publication/327679826_Monte_Carlo_Tree_Search_for_Quoridor
5. Knuth, D. E., & Moore, R. W. (1975). An analysis of alpha-beta pruning. *Artificial Intelligence*, 6(4), 293–326.
6. Hart, P. E., Nilsson, N. J., & Raphael, B. (1968). A formal basis for the heuristic determination of minimum cost paths. *IEEE Transactions on Systems Science and Cybernetics*, 4(2), 100–107.
7. Russell, S., & Norvig, P. (2020). *Artificial Intelligence: A Modern Approach* (4th ed.). Pearson.
8. TheQuoridor.com. *Quoridor Rules — Complete Guide*. https://thequoridor.com/rules

---

## 9. Appendices

### 9.1 Team Members and Roles

| Member | Student ID | Level | Department | Role |
|---|---|---|---|---|
| [Name] | [ID] | [Level] | [Department] | Requirements analysis, interface design, experiment documentation |
| [Name] | [ID] | [Level] | [Department] | Game engine, movement and wall rules, unit tests |
| [Name] | [ID] | [Level] | [Department] | Minimax and Alpha-Beta research, evaluation functions |
| [Name] | [ID] | [Level] | [Department] | Pygame rendering, results analysis, references |

### 9.2 File Structure

```
Quoridor-Game---Pygame-main/
├── main.py                 # main game loop
├── constants.py            # board size and colours
├── utils_functions.py      # coordinate conversion and game factory
├── Game/
│   ├── Board.py            # walls and legal moves
│   ├── GameState.py        # rules and state transitions
│   ├── Player.py           # pawn and wall budget
│   └── pathfinding.py      # BFS and shortest path
├── AI/
│   ├── AIAgent.py          # move selection
│   ├── alpha_beta.py       # pruned search
│   └── minimax.py          # plain Minimax baseline
├── UI/
│   ├── Renderer.py         # drawing
│   └── StartScreen.py      # start screen
└── tests/                  # unit tests
```

### 9.3 Run and Test Commands

```bash
# Run the game (after installing pygame)
python main.py

# Run the unit tests
python -m unittest discover -s tests
```

### 9.4 Reproducibility Notes

The raw experiment results are stored in `experiments/results/`, and the procedure can be reproduced with the commands documented in `experiments/run_experiments.py`. Each experiment uses a fixed seed and depends on no external state.

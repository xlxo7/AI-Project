# Literature Review — Six Reviewed Studies

This document collects six peer-reviewed or academic studies that the team discussed. Each review summarises the topic, the method, the evidence and the relevance to Project #5 (an intelligent Quoridor player), and explains what the project takes — and what it deliberately does not take — from each source.

---

## 1. Shannon, C. E. (1950). Programming a Computer for Playing Chess

- **Venue:** The London, Edinburgh, and Dublin Philosophical Magazine and Journal of Science, 7th series, Vol. 41, No. 314, pp. 256–275.
- **DOI:** 10.1080/14786445008521796.

**Topic.** Shannon established that a deterministic, two-player game can be played by a machine using (a) a board representation, (b) a search over the move tree, and (c) an approximate evaluation function.

**Method.** He proposed that a machine should not attempt a perfect game — chess's game-tree complexity (estimated at ~10^120 variations) is astronomical — but should play a *good* game using the best available evaluation at a bounded depth. He also distinguished two strategies: Type A (brute-force, all legal moves) and Type B (selective, promising moves first).

**Evidence.** He showed that a simple linear evaluation function can separate good from bad positions, and that the choice of strategy matters more than raw speed.

**Relevance.** This is the conceptual foundation of the search in Project #5. The design adopts the same compromise: a depth-limited search rather than a perfect game. The heuristic evaluation used here is deliberately a fixed linear-feature function, not a genetically tuned one — the same line of thought as Shannon's simplified evaluation.

**What we take.** The idea of preferring an approximate score to an unsolvable exact answer, and the principle that move ordering matters.

**What we do not take.** Shannon's specific weighting of piece values, which has no natural analogue in Quoridor.

---

## 2. Lee, C. Y. (1961). An Algorithm for Path Connections and Its Applications

- **Venue:** IEEE Transactions on Electronic Computers, EC-10(3), pp. 346–365.
- **DOI:** 10.1109/TEC.1961.5219222.

**Topic.** Solving path-connection problems for logical drawing, wiring and optimal route finding.

**Method.** A breadth-first approach that finds a path between two points while crossing the fewest existing paths (minimal crossing), avoiding preset obstacles, and, in its minimal-distance variant, finds a shortest path.

**Evidence.** The minimal-distance version was programmed on an IBM 704 and produced shortest routes.

**Relevance.** BFS is the shortest-path engine of the project. The central principle — that a layer-by-layer sweep gives the shortest route without having to track all possible routes — is used both for the evaluation function and for the no-trapping check.

**What we take.** The minimal-distance specialisation of path connection and its use as a lightweight evaluation signal.

**What we do not take.** The multi-path crossing-minimisation problem; it has no counterpart in this single-agent/two-pawn game.

---

## 3. Hart, P. E., Nilsson, N. J., & Raphael, B. (1968). A Formal Basis for the Heuristic Determination of Minimum Cost Paths

- **Venue:** IEEE Transactions on Systems Science and Cybernetics, SSC-4(2), pp. 100–107.

**Topic.** The formal basis for A* and for admissible heuristic search.

**Method.** A* expands the node with the lowest f(n) = g(n) + h(n), where g(n) is the exact cost so far and h(n) is an admissible heuristic — i.e. one that never overestimates the true remaining cost. The paper shows that this guarantees an optimal solution.

**Evidence.** The formal optimality proof, and a series of controlled experiments showing that good admissible heuristics greatly reduce the number of nodes expanded.

**Relevance.** The project uses BFS instead of A*. The reason is the uniform-cost shape of the game: every step costs one, so a BFS-like layer-by-layer sweep already gives the shortest true path. An A* with the Manhattan-distance heuristic would add no information, because the Manhattan distance in Quoridor — which ignores walls — is uninformative and would be misleading, not admissible.

**What we take.** The principle that the heuristic must never overestimate the remaining cost, which is why the project uses the exact BFS shortest-path length rather than an open-board distance.

**What we do not take.** The full A* machinery; the uniform-cost case makes it unnecessary.

---

## 4. Knuth, D. E., & Moore, R. W. (1975). An analysis of alpha-beta pruning

- **Venue:** Artificial Intelligence, Vol. 6, No. 4, pp. 293–326.
- **DOI:** 10.1016/0004-3702(75)90019-3.

**Topic.** The analysis of alpha-beta pruning for game-tree search.

**Method.** The paper proves the correctness of alpha-beta pruning and derives bounds for its running time. It shows that alpha-beta is optimal in a certain sense, and that the best-case complexity is O(b^(d/2)) instead of O(b^d) for Minimax — provided that the most promising branches are examined first.

**Evidence.** Formal correctness and best/worst-case complexity bounds, with the key dependency on ordering: the better the ordering, the larger the pruning effect.

**Relevance.** The Alpha-Beta implementation is the central optimisation of the search. The paper's claim that move ordering dominates the size of the reduced tree is confirmed by the project's measurements: root-window Alpha-Beta examined 97.2 % fewer nodes than Minimax at depth 2 across 16 conditions, with a median speed-up of 50×.

**What we take.** The window carried to the root of the tree — instead of resetting alpha and beta for each root action — is the single biggest optimisation.

**What we do not take.** A static ordering or a pre-computed ordering scheme; the ordering is generated dynamically, from the rules and the heuristic.

---

## 5. Mertens, P. J. C. (2006). A Quoridor-playing Agent

- **Venue:** Bachelor's thesis, Maastricht University.
- **URL:** https://project.dke.maastrichtuniversity.nl/games/files/bsc/Mertens_BSc-paper.pdf

**Topic.** Designing and evaluating a Quoridor-playing agent.

**Method.** A depth-limited Minimax with Alpha-Beta (typically depth 2), BFS to verify that a route still existed after a wall was placed, and several linearly weighted evaluation features. 100 games were played per experiment.

**Evidence.** The thesis reports results that it describes as "club-level" because of the limited depth. The few experiments that are reported do not compare the four heuristics head-to-head, and the thesis does not explicitly measure the effect of carrying the window to the root.

**Relevance.** Mertens' agent is the closest predecessor to the project: same game, same search engine, same wall-validation principle, same feature-based evaluation.

**What we take.** The use of BFS for both evaluation and validity, and the linear-feature evaluation.

**What we do not take.** The single-depth comparison, the lack of an explicit four-heuristic tournament, and the absence of a window-at-root measurement. These are exactly the questions the project answers.

---

## 6. Glendenning, L. (2005). Mastering Quoridor

- **Venue:** Bachelor's thesis, University of New Mexico.
- **URL:** https://www.labri.fr/perso/renault/working/teaching/projets/files/glendenning_ugrad_thesis.pdf

**Topic.** Designing and tuning a Quoridor-playing agent.

**Method.** Minimax with Alpha-Beta, and a genetic algorithm to tune the weights of a linear evaluation function. Features included shortest-path distance, Manhattan distance and the number of remaining walls.

**Evidence.** The result underlines how sensitive performance is to the relative weighting of features, and the quality of the final weights depends strongly on the training set.

**Relevance.** The project takes this same question and answers it explicitly: instead of a genetic search over a fixed feature set, four hand-designed heuristics are compared pairwise at depth 2 with 24 games per pairing and colour swap.

**What we take.** The observation that the relative weighting of features matters, and that a heuristic-tuning experiment is necessary.

**What we do not take.** The genetic tuning; it is expensive and the weights are specific to the training set. The simpler comparison used here is much easier to reproduce and explain.

---

## Further reading (not reviewed here)

- Massagué Respall, V., Brown, J. A., & Aslam, H. (2018). *Monte Carlo Tree Search for Quoridor*. ResearchGate. https://www.researchgate.net/publication/327679826_Monte_Carlo_Tree_Search_for_Quoridor
- Schaeffer, J. (1989). *The history heuristic and alpha-beta search enhancements in practice*. IEEE Transactions on Pattern Analysis and Machine Intelligence, 11(11), 1203–1212. https://doi.org/10.1109/34.42858
- Sanchez, D., & Florez, H. (2018). *Improving game modeling for the Quoridor game state using graph databases*. AISC 721, ICITS 2018, 333–342. https://doi.org/10.1007/978-3-319-73450-7_32
- Russell, S., & Norvig, P. (2020). *Artificial Intelligence: A Modern Approach* (4th ed.). Pearson.

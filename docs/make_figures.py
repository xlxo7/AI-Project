"""Generate the figures used in the project report from the formal experiment results.

Diagrams (block diagram, class diagram, flowcharts) describe the verified
implementation rather than any measured quantity. Charts read
``experiments/results/search_summary.csv`` and
``experiments/results/game_summary.csv``.
"""
from __future__ import annotations

import csv
from pathlib import Path
from statistics import mean

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Polygon

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "experiments" / "results"
FIGURES = Path(__file__).resolve().parent / "figures"
FIGURES.mkdir(parents=True, exist_ok=True)

NAVY = "#1f3a5f"
BLUE = "#dbeafe"
LIGHT_BLUE = "#eef4fb"
GREEN = "#e3f2e1"
AMBER = "#fdf1d8"
RED = "#f7dedb"
GREY = "#f2f4f7"
TEXT = "#1b1b1b"


def canvas(width=13, height=7):
    fig, ax = plt.subplots(figsize=(width, height), dpi=200)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    fig.subplots_adjust(left=0, right=1, top=1, bottom=0)
    return fig, ax


def box(ax, x, y, w, h, title, body="", fc=LIGHT_BLUE, ec=NAVY, fs=8.5, title_fs=9.2):
    patch = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.02,rounding_size=0.8",
        linewidth=1.1, edgecolor=ec, facecolor=fc,
    )
    ax.add_patch(patch)
    ax.text(x + w / 2, y + h - 1.1, title, ha="center", va="top",
            fontsize=title_fs, fontweight="bold", color=NAVY)
    if body:
        ax.text(x + w / 2, y + h - 4.0, body, ha="center", va="top",
                fontsize=fs, color=TEXT, linespacing=1.25)


def arrow(ax, x1, y1, x2, y2, label="", color=NAVY, rad=0.0, lw=1.2):
    arr = FancyArrowPatch(
        (x1, y1), (x2, y2),
        arrowstyle="-|>", mutation_scale=12,
        color=color, linewidth=lw,
        connectionstyle=f"arc3,rad={rad}",
        shrinkA=1, shrinkB=1,
    )
    ax.add_patch(arr)
    if label:
        ax.text((x1 + x2) / 2, (y1 + y2) / 2 + 1.0, label, ha="center", va="bottom",
                fontsize=7.2, color=color, style="italic")


def diamond(ax, cx, cy, w, h, text, fc=AMBER, ec="#9a6a12", fs=7.6):
    points = [(cx, cy + h / 2), (cx + w / 2, cy), (cx, cy - h / 2), (cx - w / 2, cy)]
    ax.add_patch(Polygon(points, closed=True, facecolor=fc, edgecolor=ec, linewidth=1.1))
    ax.text(cx, cy, text, ha="center", va="center", fontsize=fs, color=TEXT, linespacing=1.15)


def save(fig, name):
    path = FIGURES / name
    fig.savefig(path, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("wrote", path)


# ---------------------------------------------------------------- diagrams
def block_diagram():
    fig, ax = canvas(13, 6.4)
    box(ax, 1, 52, 16, 18, "User Input", "mode · name · colour\nclick / H-V wall", fc=BLUE)
    box(ax, 22, 52, 16, 18, "Game State", "pawns · walls · turn\nhistory / winner", fc=BLUE)
    box(ax, 43, 52, 16, 18, "Legal Move\nGenerator", "moves + jumps\nwall candidates", fc=BLUE)
    box(ax, 64, 52, 17, 18, "AI Search", "Minimax\nAlpha-Beta\nheuristic", fc=GREEN)
    box(ax, 86, 52, 13, 18, "Action\nValidator", "geometry\n+ no-trapping", fc=AMBER)
    box(ax, 86, 10, 13, 22, "Renderer / UI", "board · preview\npanels · winner", fc=GREY)
    box(ax, 64, 10, 17, 22, "Pathfinding", "BFS shortest path\nfor both pawns", fc=GREY)
    box(ax, 43, 10, 16, 22, "Rule Engine", "overlap / crossing\n10 walls per player", fc=GREY)
    arrow(ax, 17, 61, 22, 61)
    arrow(ax, 38, 61, 43, 61)
    arrow(ax, 59, 61, 64, 61)
    arrow(ax, 81, 61, 86, 61)
    arrow(ax, 92.5, 52, 92.5, 32, "commit action")
    arrow(ax, 72.5, 32, 72.5, 52, "path distances")
    arrow(ax, 51, 32, 51, 52, "legal walls")
    ax.text(50, 2.5, "Solid arrows: data / control flow. The search never mutates the live state: "
                      "it clones it, evaluates and rolls back.",
            ha="center", fontsize=7.2, color="#444444", style="italic")
    save(fig, "block_diagram.png")


def class_diagram():
    fig, ax = canvas(13, 7)
    box(ax, 2, 62, 28, 22, "GameState", "board: Board\ncurrent / next: Player\nwinner: Player?\nlegal actions / apply\nevaluate(heuristic)", fc=BLUE)
    box(ax, 38, 62, 22, 15, "Board", "h_walls / v_walls\nis_wall_legal()\nget_legal_moves()", fc=GREY)
    box(ax, 38, 20, 22, 15, "Player", "position / goal_row\nnumber_of_walls\nhas_won", fc=GREY)
    box(ax, 69, 62, 22, 15, "AIAgent", "depth / heuristic\nget_best_action()\nstats (nodes, cutoffs)", fc=GREEN)
    box(ax, 69, 20, 22, 15, "Renderer", "draw_board()\ndraw_walls()\ndraw_player()", fc=AMBER)
    box(ax, 2, 20, 28, 15, "StartScreen", "mode · names\ncolour · START", fc=AMBER)
    arrow(ax, 30, 73, 38, 73, "1 ─ 1")
    arrow(ax, 30, 50, 38, 30, "1 ─ 2", rad=-0.15)
    arrow(ax, 15, 35, 15, 62, "creates", rad=0.0)
    arrow(ax, 69, 69, 69, 35, "", rad=0.0)
    ax.text(70, 52, "searches", ha="left", fontsize=7.2, color=NAVY, style="italic")
    ax.text(50, 8, "AIAgent clones the state rather than mutating it; Alpha-Beta and Minimax share the "
                    "same generated ordering and the same evaluation.",
            ha="center", fontsize=7.2, color="#444444", style="italic")
    save(fig, "class_diagram.png")


def minimax_flowchart():
    fig, ax = canvas(9, 11)
    box(ax, 30, 92, 40, 7, "Start: minimax(state, depth, turn)", fc=BLUE, fs=8)
    diamond(ax, 50, 80, 40, 10, "Winner?\n(terminal state)")
    box(ax, 84, 77, 12, 7, "±100000\n± depth", fc=RED, fs=7)
    diamond(ax, 50, 66, 40, 10, "Depth = 0?")
    box(ax, 84, 63, 12, 7, "evaluate()", fc=GREEN, fs=7)
    box(ax, 30, 48, 40, 7, "Generate legal actions", fc=LIGHT_BLUE, fs=8)
    box(ax, 30, 34, 40, 7, "For each action:\nclone · apply · recurse", fc=LIGHT_BLUE, fs=8)
    diamond(ax, 50, 19, 40, 11, "Whose turn?\nMAX or MIN?")
    box(ax, 30, 6, 40, 7, "Return best score", fc=GREEN, fs=8)
    arrow(ax, 50, 92, 50, 85)
    arrow(ax, 50, 75, 50, 73)
    arrow(ax, 50, 61, 50, 55)
    arrow(ax, 50, 48, 50, 41)
    arrow(ax, 50, 34, 50, 24.5)
    arrow(ax, 50, 13.5, 50, 13)
    arrow(ax, 70, 80, 84, 80.5)
    arrow(ax, 70, 66, 84, 66.5)
    ax.text(50, 2, "MAX: best = max(best, score)    |    MIN: best = min(best, score)",
            ha="center", fontsize=7.4, color="#444444")
    save(fig, "minimax_flowchart.png")


def alpha_beta_flowchart():
    fig, ax = canvas(10, 12)
    box(ax, 16, 92, 68, 6, "alpha_beta(state, depth, turn,\nalpha, beta)", fc=BLUE, fs=7.8)
    diamond(ax, 50, 81, 42, 9, "Winner?")
    box(ax, 82, 78, 15, 6, "return\n±100000", fc=RED, fs=7.5)
    diamond(ax, 50, 68, 42, 9, "Depth = 0?")
    box(ax, 82, 65, 15, 6, "return\nevaluate()", fc=GREEN, fs=7.5)
    box(ax, 16, 51, 68, 6, "MAX: best = −∞\nMIN: best = +∞", fc=LIGHT_BLUE, fs=7.6)
    box(ax, 16, 39, 68, 6, "for each legal action:\nclone · apply · recurse", fc=LIGHT_BLUE, fs=7.6)
    box(ax, 16, 24, 68, 11, "MAX:  update if score > best;\n       alpha = max(alpha, best)\nMIN:  update if score < best;\n       beta = min(beta, best)", fc=GREY, fs=7.2)
    diamond(ax, 50, 15, 42, 9, "alpha ≥ beta?")
    box(ax, 82, 12, 15, 6, "return best\n(cut off)", fc=RED, fs=7.5)
    box(ax, 16, 3, 68, 5.5, "return (best, choice)  --  choice = the best action", fc=GREEN, fs=7.4)
    arrow(ax, 50, 92, 50, 86.5)
    arrow(ax, 72, 81, 82, 81.5)
    arrow(ax, 50, 76.5, 50, 73)
    arrow(ax, 72, 68, 82, 68.5)
    arrow(ax, 50, 63.5, 50, 57.5)
    arrow(ax, 50, 51, 50, 45.5)
    arrow(ax, 50, 39, 50, 35.5)
    arrow(ax, 50, 24, 50, 19.5)
    arrow(ax, 72, 15, 82, 15.5)
    arrow(ax, 50, 10.5, 50, 8.6)
    ax.text(50, 0.5, "Alpha-beta returns the same minimax value; it only avoids exploring branches that cannot change the decision.", ha="center", fontsize=7.0, color="#444444", style="italic")
    save(fig, "alpha_beta_flowchart.png")


def bfs_flowchart():
    fig, ax = canvas(10, 11)
    box(ax, 20, 92, 60, 6, "shortest_path_cells(board, pawn, goal_row)", fc=BLUE, fs=7.3)
    diamond(ax, 50, 81, 46, 9, "Pawn already\nin goal row?")
    box(ax, 80, 78, 18, 7, "return [cell]", fc=GREEN, fs=7.5)
    box(ax, 20, 67, 60, 7, "start queue: [pawn]\nvisited: {pawn}\nparent: {}", fc=LIGHT_BLUE, fs=7.6)
    diamond(ax, 50, 56, 46, 9, "Queue empty?")
    box(ax, 80, 53, 18, 7, "return None", fc=RED, fs=7.5)
    box(ax, 20, 42, 60, 6, "pop cell", fc=LIGHT_BLUE, fs=8)
    diamond(ax, 50, 33, 46, 9, "At goal row?")
    box(ax, 80, 30, 18, 7, "reconstruct\nand return", fc=GREEN, fs=7.5)
    box(ax, 20, 18, 60, 7, "enqueue each free\nneighbour; set parent", fc=GREY, fs=7.6)
    arrow(ax, 50, 92, 50, 86)
    arrow(ax, 60, 83.5, 80, 82.5)
    arrow(ax, 50, 76.5, 50, 74.5)
    arrow(ax, 50, 67, 50, 61.5)
    arrow(ax, 60, 56, 80, 56.5)
    arrow(ax, 50, 51.5, 50, 48.5)
    arrow(ax, 50, 42, 50, 38.5)
    arrow(ax, 60, 34, 80, 34)
    arrow(ax, 50, 28.5, 50, 25.5)
    arrow(ax, 26, 18, 14, 18, "")
    arrow(ax, 14, 18, 14, 51, "")
    arrow(ax, 14, 56, 27, 56, "loop")
    ax.text(50, -1.5, "BFS gives the shortest route and is used both for evaluation and for the no-trapping rule.",
            ha="center", fontsize=7.0, color="#444444", style="italic")
    save(fig, "bfs_flowchart.png")


def wall_validation_flowchart():
    fig, ax = canvas(10, 11)
    box(ax, 28, 91, 44, 6, "Candidate wall (r, c, orientation)", fc=BLUE, fs=7.6)
    diamond(ax, 50, 81, 44, 10, "Inside board?\nnot on border?")
    box(ax, 82, 78, 16, 6, "reject", fc=RED, fs=7.5)
    diamond(ax, 50, 66, 44, 10, "Overlap or cross\nan existing wall?")
    box(ax, 82, 63, 16, 6, "reject", fc=RED, fs=7.5)
    diamond(ax, 50, 51, 44, 10, "Player\nstill has a wall?")
    box(ax, 82, 48, 16, 6, "reject", fc=RED, fs=7.5)
    diamond(ax, 50, 36, 44, 10, "Not on either\ncurrent shortest path?")
    box(ax, 82, 33, 16, 6, "accept", fc=GREEN, fs=7.5)
    box(ax, 28, 18, 44, 7, "Add tentatively\nBFS both pawns → goal", fc=GREY, fs=7.6)
    diamond(ax, 50, 8, 40, 10, "Paths\nsurvive?")
    box(ax, 4, 5, 20, 6, "accept\n(keep wall)", fc=GREEN, fs=7.5)
    box(ax, 82, 5, 16, 6, "reject", fc=RED, fs=7.5)
    arrow(ax, 50, 91, 50, 86.5)
    arrow(ax, 73, 81, 82, 81)
    arrow(ax, 50, 76, 50, 72)
    arrow(ax, 72, 66, 82, 66.5)
    arrow(ax, 50, 61, 50, 56.5)
    arrow(ax, 72, 51, 82, 51.5)
    arrow(ax, 50, 46, 50, 42.5)
    arrow(ax, 72, 33, 82, 33.5)
    arrow(ax, 50, 31, 50, 25.5)
    arrow(ax, 50, 18, 50, 13.5)
    arrow(ax, 40, 7.5, 24, 8.5)
    arrow(ax, 60, 7.5, 82, 8.5)
    ax.text(50, -2.5, "A wall not lying on either current path is accepted without re-running BFS; "
                      "the rest are verified individually.", ha="center", fontsize=7.0, color="#444444", style="italic")
    save(fig, "wall_validation_flowchart.png")


# ---------------------------------------------------------------- charts
def load_search():
    return list(csv.DictReader((RES / "search_summary.csv").open()))


def load_games():
    return list(csv.DictReader((RES / "games.csv").open()))


def load_game_summary():
    return list(csv.DictReader((RES / "game_summary.csv").open()))


def node_counts_plot():
    rows = load_search()
    per = {}
    for d in ("1", "2"):
        sub = [r for r in rows if r["depth"] == d]
        per[d] = (mean(float(r["minimax_nodes"]) for r in sub),
                  mean(float(r["ab_nodes"]) for r in sub))
    fig, ax = plt.subplots(figsize=(7.5, 4.4), dpi=200)
    labels = ["Depth 1", "Depth 2"]
    x = range(len(labels))
    minimax = [per["1"][0], per["2"][0]]
    alpha = [per["1"][1], per["2"][1]]
    bars1 = ax.bar([i - 0.2 for i in x], minimax, width=0.36, label="Minimax", color=AMBER, edgecolor=NAVY)
    bars2 = ax.bar([i + 0.2 for i in x], alpha, width=0.36, label="Alpha-Beta", color=GREEN, edgecolor=NAVY)
    ax.set_yscale("log")
    ax.set_ylabel("Mean expanded nodes (log scale)")
    ax.set_ylim(100, 30000)
    ax.set_xticks(list(x)); ax.set_xticklabels(labels)
    ax.set_title("Minimax vs Alpha-Beta — all 4 fixtures × 4 heuristics (mean per depth)", fontsize=9, color=NAVY)
    for bars in (bars1, bars2):
        for bar in bars:
            v = bar.get_height()
            ax.text(bar.get_x() + bar.get_width() / 2, v * 1.12, f"{v:,.0f}",
                    ha="center", fontsize=7.2)
    ax.legend(frameon=False, fontsize=9)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    save(fig, "node_counts.png")


def node_totals_plot():
    rows = load_search()
    tot_mm = sum(int(r["minimax_nodes"]) for r in rows)
    tot_ab = sum(int(r["ab_nodes"]) for r in rows)
    fig, ax = plt.subplots(figsize=(7.5, 4.2), dpi=200)
    bars = ax.bar(["Minimax\n(all 32 fixtures × conditions)", "Alpha-Beta\n(all 32 conditions)"], [tot_mm, tot_ab], color=[AMBER, GREEN], edgecolor=NAVY)
    for bar, v in zip(bars, [tot_mm, tot_ab]):
        ax.text(bar.get_x() + bar.get_width() / 2, v + 3000, f"{v:,} nodes", ha="center", fontsize=9)
    ax.set_yscale("log")
    ax.set_ylabel("Total nodes examined (log scale)")
    ax.set_title(f"Depth 2 — total nodes over 16 conditions: Alpha-Beta examined {tot_mm - tot_ab:,} fewer nodes ({100 * (tot_mm - tot_ab) / tot_mm:.1f}%)", fontsize=10, color=NAVY)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    save(fig, "node_totals.png")


def time_plot():
    rows = load_search()
    per = {}
    for d in ("1", "2"):
        sub = [r for r in rows if r["depth"] == d]
        per[d] = (mean(float(r["minimax_ms"]) for r in sub),
                  mean(float(r["ab_ms"]) for r in sub))
    fig, ax = plt.subplots(figsize=(7.5, 4.2), dpi=200)
    labels = ["Depth 1", "Depth 2"]
    x = range(len(labels))
    mm = [per["1"][0], per["2"][0]]
    ab = [per["1"][1], per["2"][1]]
    bars1 = ax.bar([i - 0.2 for i in x], mm, width=0.36, label="Minimax", color=AMBER, edgecolor=NAVY)
    bars2 = ax.bar([i + 0.2 for i in x], ab, width=0.36, label="Alpha-Beta", color=GREEN, edgecolor=NAVY)
    ax.set_yscale("log")
    ax.set_ylabel("Mean decision time (ms, log scale)")
    ax.set_xticks(list(x)); ax.set_xticklabels(labels)
    ax.set_title("Mean decision time per depth (4 fixtures × 4 heuristics)", fontsize=10, color=NAVY)
    for bars in (bars1, bars2):
        for bar in bars:
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() * 1.12, f"{bar.get_height():.1f} ms", ha="center", fontsize=7.5)
    ax.legend(frameon=False, fontsize=9)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    save(fig, "time_vs_depth.png")


def win_rates_plot():
    rows = load_games()
    pairs = [("path", "mobility"), ("path", "wall"), ("path", "shortest"),
             ("mobility", "wall"), ("mobility", "shortest"), ("wall", "shortest")]
    labels = ["Path · Mobility", "Path · Wall", "Path · Shortest",
              "Mobility · Wall", "Mobility · Shortest", "Wall · Shortest"]
    a_wins, b_wins = [], []
    total = 0
    for a, b in pairs:
        aw = bw = 0
        games = [g for g in rows if g["experiment"] == "heuristic" and
                 {g["p1"], g["p2"]} == {a, b}]
        for g in games:
            winner = int(g["winner"])
            if winner == 1:
                if g["p1"] == a: aw += 1
                else: bw += 1
            elif winner == 2:
                if g["p2"] == a: aw += 1
                else: bw += 1
        a_wins.append(aw); b_wins.append(bw)
        total = len(games)
    fig, ax = plt.subplots(figsize=(9, 4.4), dpi=200)
    x = range(len(pairs))
    ax.bar([i - 0.19 for i in x], a_wins, width=0.36, color=BLUE, edgecolor=NAVY, label="Higher-ranked heuristic (path > mobility > wall > shortest)")
    ax.bar([i + 0.19 for i in x], b_wins, width=0.36, color=AMBER, edgecolor="#9a6a12", label="Other heuristic")
    ax.set_xticks(list(x)); ax.set_xticklabels(labels, fontsize=8.5, rotation=18, ha="right")
    ax.set_ylabel("Wins")
    ax.set_title(f"Head-to-head results at depth 2 — {total} games per pairing", fontsize=10, color=NAVY)
    ax.legend(frameon=False, fontsize=8)
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_ylim(0, max(max(a_wins), max(b_wins)) + 2)
    fig.tight_layout()
    save(fig, "win_rates.png")


def heuristic_win_pct_plot():
    rows = load_game_summary()
    rows = [r for r in rows if r["experiment"] == "heuristic"]
    names = [r["agent"] for r in rows]
    win_pct = [float(r["win_pct"]) for r in rows]
    walls = [float(r["mean_own_walls"]) for r in rows]
    plies = [float(r["mean_plies"]) for r in rows]
    fig, ax = plt.subplots(figsize=(8.2, 4.4), dpi=200)
    bars = ax.bar(names, win_pct, color=[BLUE, GREEN, AMBER, RED], edgecolor=NAVY, width=0.6)
    for bar, v, w, p in zip(bars, win_pct, walls, plies):
        ax.text(bar.get_x() + bar.get_width() / 2, v + 1.2, f"{v:.1f}%", ha="center", fontsize=8.5)
        ax.text(bar.get_x() + bar.get_width() / 2, 0.5, f"{w:.1f} walls\n{p:.1f} plies", va="bottom", ha="center", fontsize=7, color="#33445E")
    ax.set_ylabel("Win percentage (over 72 games)")
    ax.set_ylim(0, 70)
    ax.set_title("Heuristic comparison — wins and mean play style", fontsize=10, color=NAVY)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    save(fig, "heuristic_win_pct.png")


def wall_usage_plot():
    rows = load_game_summary()
    names = [r["agent"] for r in rows if r["experiment"] == "heuristic"]
    walls = [float(r["mean_own_walls"]) for r in rows if r["experiment"] == "heuristic"]
    labels = {"path": "Path", "mobility": "Path + mobility", "wall": "Wall-weighted", "shortest": "Distance-first"}
    fig, ax = plt.subplots(figsize=(7.5, 4), dpi=200)
    bars = ax.bar([labels[h] for h in names], walls, color=[BLUE, GREEN, AMBER, RED], edgecolor=NAVY, width=0.55)
    ax.set_ylabel("Average walls placed per game")
    ax.set_title("Wall usage by heuristic (own pawns only)", fontsize=10, color=NAVY)
    for bar, v in zip(bars, walls):
        ax.text(bar.get_x() + bar.get_width() / 2, v + 0.12, f"{v:.2f}", ha="center", fontsize=8.5)
    ax.set_ylim(0, max(walls) + 1.3)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    save(fig, "wall_usage.png")


def depth_plot():
    rows = load_game_summary()
    rows = [r for r in rows if r["experiment"] == "depth"]
    names = [r["agent"] for r in rows]
    walls = [float(r["mean_own_walls"]) for r in rows]
    ms = [float(r["median_ms"]) for r in rows]
    labels = [f"Depth {n}" for n in names]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.4), dpi=200)
    x = range(len(labels))
    ax1.bar(labels, walls, color=BLUE, edgecolor=NAVY, width=0.5)
    for bar in ax1.containers[0]:
        ax1.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.15, f"{bar.get_height():.1f}",
                 ha="center", fontsize=9)
    ax1.set_ylabel("Mean own walls / game")
    ax1.set_title("Play style — walls per game", fontsize=10, color=NAVY)
    ax1.set_ylim(0, max(walls) + 2)
    ax1.spines[["top", "right"]].set_visible(False)
    ax2.bar(labels, ms, color=AMBER, edgecolor=NAVY, width=0.5)
    for bar in ax2.containers[0]:
        ax2.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.3, f"{bar.get_height():.1f} ms",
                 ha="center", fontsize=9)
    ax2.set_ylabel("Median decision time (ms)")
    ax2.set_title("Cost — decisions per game", fontsize=10, color=NAVY)
    ax2.set_ylim(0, max(ms) + 2)
    ax2.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    save(fig, "depth_comparison.png")


if __name__ == "__main__":
    block_diagram()
    class_diagram()
    minimax_flowchart()
    alpha_beta_flowchart()
    bfs_flowchart()
    wall_validation_flowchart()
    node_counts_plot()
    node_totals_plot()
    time_plot()
    win_rates_plot()
    heuristic_win_pct_plot()
    wall_usage_plot()
    depth_plot()

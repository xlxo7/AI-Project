"""Generate the figures used in the project report."""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Polygon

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
        lines = body.split("\n")
        ax.text(x + w / 2, y + h - 4.0, "\n".join(lines), ha="center", va="top",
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
    points = [
        (cx, cy + h / 2), (cx + w / 2, cy), (cx, cy - h / 2), (cx - w / 2, cy),
    ]
    ax.add_patch(Polygon(points, closed=True, facecolor=fc, edgecolor=ec, linewidth=1.1))
    ax.text(cx, cy, text, ha="center", va="center", fontsize=fs, color=TEXT, linespacing=1.15)


def save(fig, name):
    path = FIGURES / name
    fig.savefig(path, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("wrote", path)


# ---------------------------------------------------------------- block diagram
def block_diagram():
    fig, ax = canvas(13, 6.2)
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
    ax.text(50, 2.5, "Solid arrows: data / control flow.  The search never mutates the live state: it clones it, "
                      "evaluates and rolls back.",
            ha="center", fontsize=7.2, color="#444444", style="italic")
    save(fig, "block_diagram.png")


# ---------------------------------------------------------------- class diagram
def class_diagram():
    fig, ax = canvas(13, 7)
    box(ax, 2, 62, 28, 22, "GameState", "board: Board\ncurrent / next: Player\nwinner: Player?\nlegal_actions()\nplace_wall() / move_player()\nevaluate(heuristic)", fc=BLUE)
    box(ax, 38, 62, 22, 15, "Board", "h_walls: set\nv_walls: set\nis_wall_legal()\nget_legal_moves()", fc=GREY)
    box(ax, 38, 20, 22, 15, "Player", "position: (row, col)\ngoal_row\nnumber_of_walls\nhas_won", fc=GREY)
    box(ax, 69, 62, 22, 15, "AIAgent", "depth\nheuristic\nget_best_action()", fc=GREEN)
    box(ax, 69, 20, 22, 15, "Renderer", "draw_board()\ndraw_walls()\ndraw_player()", fc=AMBER)
    box(ax, 2, 20, 28, 15, "StartScreen", "mode · names\ncolour · START", fc=AMBER)
    arrow(ax, 30, 73, 38, 73, "1 ── 1")
    arrow(ax, 30, 50, 38, 30, "1 ── 2", rad=-0.15)
    arrow(ax, 15, 35, 15, 62, "creates", rad=0.0)
    arrow(ax, 69, 69, 69, 35, "", rad=0.0)
    ax.text(70, 52, "searches", ha="left", fontsize=7.2, color=NAVY, style="italic")
    ax.text(50, 8, "AIAgent does not mutate the live GameState during search: every candidate is cloned, "
                    "evaluated and discarded.", ha="center", fontsize=7.2, color="#444444", style="italic")
    save(fig, "class_diagram.png")


# ---------------------------------------------------------------- minimax flowchart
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


# ---------------------------------------------------------------- alpha-beta flowchart
def alpha_beta_flowchart():
    fig, ax = canvas(9, 11.5)
    box(ax, 26, 95, 48, 7, "alpha_beta(state, depth, turn, alpha, beta)", fc=BLUE, fs=8)
    diamond(ax, 50, 83, 40, 10, "Winner?")
    box(ax, 86, 80, 12, 7, "±100000", fc=RED, fs=7)
    diamond(ax, 50, 68, 40, 10, "Depth = 0?")
    box(ax, 86, 65, 12, 7, "evaluate()", fc=GREEN, fs=7)
    box(ax, 30, 52, 40, 7, "alpha = −∞   beta = +∞", fc=LIGHT_BLUE, fs=8)
    box(ax, 30, 39, 40, 7, "For each legal action:\nclone · apply · recurse", fc=LIGHT_BLUE, fs=8)
    diamond(ax, 50, 25, 40, 11, "MAX or MIN?")
    box(ax, 30, 11, 40, 7, "Update alpha / beta\nreturn best score", fc=GREEN, fs=8)
    diamond(ax, 76, 36, 20, 9, "alpha ≥ beta?")
    box(ax, 66, 18, 20, 7, "cut off\nbranch", fc=RED, fs=7)
    arrow(ax, 50, 95, 50, 88)
    arrow(ax, 50, 78, 50, 75)
    arrow(ax, 50, 63, 50, 59)
    arrow(ax, 50, 32, 50, 28)
    arrow(ax, 50, 19, 50, 18)
    arrow(ax, 70, 83, 86, 83.5)
    arrow(ax, 70, 68, 86, 68.5)
    arrow(ax, 70, 42, 76, 40)
    arrow(ax, 76, 31, 76, 25)
    arrow(ax, 86, 36, 86, 25, "", color=RED)
    ax.text(50, 3, "Alpha-beta returns the same minimax value; it only avoids exploring branches "
                    "that cannot change the decision.", ha="center", fontsize=7.2, color="#444444", style="italic")
    save(fig, "alpha_beta_flowchart.png")


# ---------------------------------------------------------------- wall validation
def wall_validation_flowchart():
    fig, ax = canvas(11, 10)
    box(ax, 34, 94, 32, 7, "Candidate wall (r, c, orientation)", fc=BLUE, fs=8)
    diamond(ax, 50, 82, 36, 10, "Inside board?\nnot on border?")
    box(ax, 84, 79, 12, 7, "reject", fc=RED, fs=7)
    diamond(ax, 50, 68, 36, 10, "Overlap or cross\nan existing wall?")
    box(ax, 84, 65, 12, 7, "reject", fc=RED, fs=7)
    diamond(ax, 50, 54, 36, 10, "Player still\nhas a wall?")
    box(ax, 84, 51, 12, 7, "reject", fc=RED, fs=7)
    box(ax, 34, 40, 32, 7, "Temporarily add wall", fc=LIGHT_BLUE, fs=8)
    box(ax, 34, 27, 32, 7, "BFS: both pawns → goal row", fc=GREY, fs=8)
    diamond(ax, 50, 15, 36, 10, "Any path = None?")
    box(ax, 84, 12, 12, 7, "remove · reject", fc=RED, fs=7)
    box(ax, 34, 2, 32, 7, "Keep wall · decrement · switch turn", fc=GREEN, fs=7.5)
    arrow(ax, 50, 94, 50, 87)
    arrow(ax, 50, 77, 50, 75)
    arrow(ax, 50, 61, 50, 59)
    arrow(ax, 50, 49, 50, 47)
    arrow(ax, 50, 40, 50, 34)
    arrow(ax, 50, 27, 50, 20)
    arrow(ax, 50, 10, 50, 9)
    arrow(ax, 85, 82, 84, 82.5)
    arrow(ax, 85, 68, 84, 68.5)
    arrow(ax, 85, 54, 84, 54.5)
    arrow(ax, 85, 15, 84, 15.5)
    arrow(ax, 50, 15, 50, 9)
    ax.text(50, -3, "The implementation first checks whether a candidate wall lies on either pawn's current shortest path; "
                    "only those walls need the full BFS verification.", ha="center", fontsize=7.0, color="#444444", style="italic")
    save(fig, "wall_validation_flowchart.png")


# ---------------------------------------------------------------- plots
def load_records(name):
    path = FIGURES.parent / "results" / name
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def win_rate_plot():
    records = load_records("heuristic_depth2.jsonl")
    pairs = [("path", "mobility"), ("path", "wall"), ("mobility", "wall")]
    labels = ["Path vs\nMobility", "Path vs\nWall", "Mobility vs\nWall"]
    a_wins, b_wins = [], []
    for a, b in pairs:
        aw = bw = 0
        for r in records:
            if set(r["pair"]) != {a, b}:
                continue
            winner = r["winner"]
            if winner == "Player 1":
                if r["heuristic_player1"] == a:
                    aw += 1
                else:
                    bw += 1
            elif winner == "Player 2":
                if r["heuristic_player1"] == b:
                    aw += 1
                else:
                    bw += 1
        a_wins.append(aw)
        b_wins.append(bw)
    fig, ax = plt.subplots(figsize=(8, 4.2), dpi=200)
    x = range(len(pairs))
    ax.bar([i - 0.18 for i in x], a_wins, width=0.34, label=pairs[0][0] if False else "First heuristic", color=BLUE, edgecolor=NAVY)
    ax.bar([i + 0.18 for i in x], b_wins, width=0.34, label="Second heuristic", color=AMBER, edgecolor="#9a6a12")
    ax.set_xticks(list(x))
    ax.set_xticklabels(labels, fontsize=9)
    ax.set_ylabel("Wins (of 12 games)")
    ax.set_title("Head-to-head results at search depth 2", fontsize=10, color=NAVY)
    ax.legend(frameon=False, fontsize=8)
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_ylim(0, max(max(a_wins), max(b_wins)) + 1.5)
    fig.tight_layout()
    save(fig, "win_rates.png")


def time_depth_plot():
    fig, ax = plt.subplots(figsize=(7.5, 4.2), dpi=200)
    depths = [1, 2, 3]
    seconds = [0.010, 0.083, 7.8]
    colors = [BLUE, GREEN, AMBER]
    bars = ax.bar([str(d) for d in depths], seconds, color=colors, edgecolor=NAVY, width=0.55)
    ax.set_yscale("log")
    ax.set_ylabel("Average decision time (s, log scale)")
    ax.set_xlabel("Search depth")
    ax.set_title("Decision time grows exponentially with depth", fontsize=10, color=NAVY)
    for bar, value in zip(bars, seconds):
        ax.text(bar.get_x() + bar.get_width() / 2, value * 1.15, f"{value:.3f} s",
                ha="center", fontsize=8.5)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    save(fig, "time_vs_depth.png")


def nodes_plot():
    fig, ax = plt.subplots(figsize=(7.5, 4.2), dpi=200)
    depths = ["d = 1", "d = 2"]
    minimax = [131, 16811]
    alpha_beta = [131, 1023]
    x = range(len(depths))
    ax.bar([i - 0.18 for i in x], minimax, width=0.34, label="Minimax", color=AMBER, edgecolor="#9a6a12")
    ax.bar([i + 0.18 for i in x], alpha_beta, width=0.34, label="Alpha-beta", color=GREEN, edgecolor=NAVY)
    ax.set_yscale("log")
    ax.set_xticks(list(x))
    ax.set_xticklabels(depths)
    ax.set_ylabel("Expanded nodes (log scale)")
    ax.set_title("Alpha-beta pruning at depth 2", fontsize=10, color=NAVY)
    ax.legend(frameon=False, fontsize=8)
    for bars in ax.containers:
        for bar in bars:
            value = int(round(bar.get_height()))
            ax.text(bar.get_x() + bar.get_width() / 2, value * 1.1, f"{value:,}",
                    ha="center", fontsize=7.5)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    save(fig, "node_counts.png")


def wall_usage_plot():
    records = load_records("heuristic_depth2.jsonl")
    heuristics = ["path", "mobility", "wall"]
    labels = {"path": "Path", "mobility": "Path + mobility", "wall": "Wall-weighted"}
    averages = []
    for h in heuristics:
        values = [r["wall_moves"] for r in records if h in (r["heuristic_player1"], r["heuristic_player2"])]
        averages.append(sum(values) / len(values) if values else 0)
    fig, ax = plt.subplots(figsize=(7.5, 4), dpi=200)
    bars = ax.bar([labels[h] for h in heuristics], averages, color=[BLUE, GREEN, AMBER], edgecolor=NAVY, width=0.55)
    ax.set_ylabel("Average walls placed per game")
    ax.set_title("Wall usage by heuristic", fontsize=10, color=NAVY)
    for bar, value in zip(bars, averages):
        ax.text(bar.get_x() + bar.get_width() / 2, value + 0.1, f"{value:.1f}", ha="center", fontsize=8.5)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    save(fig, "wall_usage.png")


if __name__ == "__main__":
    block_diagram()
    class_diagram()
    minimax_flowchart()
    alpha_beta_flowchart()
    wall_validation_flowchart()
    win_rate_plot()
    time_depth_plot()
    nodes_plot()
    wall_usage_plot()

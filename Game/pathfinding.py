"""Unit-cost BFS on physical passages, not hypothetical pawn jumps."""
from collections import deque


def shortest_path_cells(board, start, goal_row):
    """One shortest path including both endpoints, or None if disconnected.

    Occupancy is temporary, so it must not be treated as a permanent wall
    during the no-trapping test. Legal jumps are handled by Board instead.
    """
    if start[0] == goal_row:
        return [start]
    parent = {start: None}
    queue = deque([start])
    while queue:
        cell = queue.popleft()
        for other in board.get_neighbors(cell):
            if other in parent:
                continue
            parent[other] = cell
            if other[0] == goal_row:
                path = [other]
                while parent[path[-1]] is not None:
                    path.append(parent[path[-1]])
                return path[::-1]
            queue.append(other)
    return None


def shortest_path(board, start, goal_row):
    """Length in open grid edges (not an exact prediction of turns to win)."""
    path = shortest_path_cells(board, start, goal_row)
    return None if path is None else len(path) - 1

from collections import deque


def shortest_path_cells(board, start, goal_row):
    """Return one shortest path from ``start`` to any cell in ``goal_row``.

    The path is returned as a list of ``(row, col)`` cells, or ``None`` when
    the goal row is unreachable.
    """
    if start[0] == goal_row:
        return [start]

    parents = {start: None}
    frontier = deque([start])

    while frontier:
        current_position = frontier.popleft()

        for neighbor in board.get_neighbors(current_position):
            if neighbor in parents:
                continue

            parents[neighbor] = current_position

            if neighbor[0] == goal_row:
                path = [neighbor]
                while parents[path[-1]] is not None:
                    path.append(parents[path[-1]])
                path.reverse()
                return path

            frontier.append(neighbor)

    return None


def shortest_path(board, start, goal_row):
    """Return the number of moves needed to reach ``goal_row``, or ``None``."""
    path = shortest_path_cells(board, start, goal_row)
    if path is None:
        return None
    return len(path) - 1

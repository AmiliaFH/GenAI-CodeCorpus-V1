from collections import deque
from functools import lru_cache


def solve(kx: int, ky: int, positions: list[list[int]]) -> int:
    n = len(positions)
    board_size = 50

    def bfs_knight_distances(start_x: int, start_y: int) -> list[list[int]]:
        dist = [[-1] * board_size for _ in range(board_size)]
        dist[start_x][start_y] = 0
        queue = deque([(start_x, start_y)])
        moves = [
            (1, 2), (1, -2), (-1, 2), (-1, -2),
            (2, 1), (2, -1), (-2, 1), (-2, -1),
        ]
        while queue:
            x, y = queue.popleft()
            for dx, dy in moves:
                nx, ny = x + dx, y + dy
                if 0 <= nx < board_size and 0 <= ny < board_size and dist[nx][ny] == -1:
                    dist[nx][ny] = dist[x][y] + 1
                    queue.append((nx, ny))
        return dist

    all_points = [(kx, ky)] + [(p[0], p[1]) for p in positions]
    m = len(all_points)

    dist_matrix = [[0] * m for _ in range(m)]
    for i, (x, y) in enumerate(all_points):
        distances = bfs_knight_distances(x, y)
        for j, (ox, oy) in enumerate(all_points):
            dist_matrix[i][j] = distances[ox][oy]

    full_mask = (1 << n) - 1

    @lru_cache(maxsize=None)
    def dp(mask: int, cur: int) -> int:
        if mask == 0:
            return 0

        captured_so_far = n - bin(mask).count("1")
        is_alice_turn = (captured_so_far % 2 == 0)

        best = float("-inf") if is_alice_turn else float("inf")

        remaining = mask
        while remaining:
            lowest_bit = remaining & (-remaining)
            i = lowest_bit.bit_length() - 1
            remaining -= lowest_bit

            pawn_index = i + 1
            cost = dist_matrix[cur][pawn_index] + dp(mask ^ lowest_bit, pawn_index)

            if is_alice_turn:
                best = max(best, cost)
            else:
                best = min(best, cost)

        return best

    result = dp(full_mask, 0)
    dp.cache_clear()
    return result



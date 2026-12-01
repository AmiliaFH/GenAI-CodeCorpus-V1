from collections import deque
from functools import lru_cache


def maxMoves(kx: int, ky: int, positions: list[list[int]]) -> int:
    BOARD_SIZE = 50
    KNIGHT_MOVES = (
        (1, 2), (2, 1), (2, -1), (1, -2),
        (-1, -2), (-2, -1), (-2, 1), (-1, 2),
    )

    def bfs(start_x: int, start_y: int) -> list[list[int]]:
        dist = [[-1] * BOARD_SIZE for _ in range(BOARD_SIZE)]
        dist[start_x][start_y] = 0
        queue = deque([(start_x, start_y)])
        while queue:
            x, y = queue.popleft()
            for dx, dy in KNIGHT_MOVES:
                nx, ny = x + dx, y + dy
                if 0 <= nx < BOARD_SIZE and 0 <= ny < BOARD_SIZE and dist[nx][ny] == -1:
                    dist[nx][ny] = dist[x][y] + 1
                    queue.append((nx, ny))
        return dist

    n = len(positions)
    points = [(kx, ky)] + [(p[0], p[1]) for p in positions]
    dist_tables = [bfs(px, py) for px, py in points]

    dist_matrix = [
        [dist_tables[i][points[j][0]][points[j][1]] for j in range(n + 1)]
        for i in range(n + 1)
    ]

    full_mask = (1 << n) - 1

    @lru_cache(maxsize=None)
    def dp(mask: int, pos: int) -> int:
        if mask == 0:
            return 0

        captured_count = n - bin(mask).count("1")
        alice_turn = captured_count % 2 == 0

        best = float("-inf") if alice_turn else float("inf")
        remaining = mask
        while remaining:
            lowest_bit = remaining & (-remaining)
            i = lowest_bit.bit_length() - 1
            cost = dist_matrix[pos][i + 1] + dp(mask ^ lowest_bit, i + 1)
            if alice_turn:
                best = max(best, cost)
            else:
                best = min(best, cost)
            remaining ^= lowest_bit

        return best

    result = dp(full_mask, 0)
    dp.cache_clear()
    return result

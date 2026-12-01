from collections import deque
from functools import lru_cache
from typing import List

BOARD_SIZE = 50
KNIGHT_MOVES = [(-2, -1), (-2, 1), (-1, -2), (-1, 2),
                 (1, -2), (1, 2), (2, -1), (2, 1)]


def _bfs_distances(start_x: int, start_y: int) -> List[List[int]]:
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


def maxMoves(kx: int, ky: int, positions: List[List[int]]) -> int:
    n = len(positions)
    all_points = positions + [[kx, ky]]

    dist_matrix = [[0] * n for _ in range(n + 1)]
    for i, (px, py) in enumerate(all_points):
        dmap = _bfs_distances(px, py)
        for j, (qx, qy) in enumerate(positions):
            dist_matrix[i][j] = dmap[qx][qy]

    full_mask = (1 << n) - 1

    @lru_cache(maxsize=None)
    def dp(mask: int, pos: int) -> int:
        if mask == 0:
            return 0

        captured = n - bin(mask).count("1")
        is_alice_turn = captured % 2 == 0

        best = float("-inf") if is_alice_turn else float("inf")
        remaining = mask
        while remaining:
            lsb = remaining & (-remaining)
            i = lsb.bit_length() - 1
            remaining -= lsb

            value = dist_matrix[pos][i] + dp(mask ^ lsb, i)
            if is_alice_turn:
                best = max(best, value)
            else:
                best = min(best, value)

        return best

    result = dp(full_mask, n)
    dp.cache_clear()
    return result


def main():
    kx, ky = 0, 2
    positions = [[1, 1], [2, 2], [3, 3]]
    print(maxMoves(kx, ky, positions))


if __name__ == "__main__":
    main()

from collections import deque
from functools import lru_cache


def main(kx, ky, positions):
    points = positions + [[kx, ky]]
    n = len(positions)
    m = n + 1
    dist = [[0] * n for _ in range(m)]
    directions = [(2, 1), (2, -1), (-2, 1), (-2, -1), (1, 2), (1, -2), (-1, 2), (-1, -2)]

    def bfs(start_x, start_y):
        board_dist = [[-1] * 50 for _ in range(50)]
        queue = deque([(start_x, start_y)])
        board_dist[start_x][start_y] = 0
        while queue:
            x, y = queue.popleft()
            d = board_dist[x][y]
            for dx, dy in directions:
                nx, ny = x + dx, y + dy
                if 0 <= nx < 50 and 0 <= ny < 50 and board_dist[nx][ny] == -1:
                    board_dist[nx][ny] = d + 1
                    queue.append((nx, ny))
        return board_dist

    for i, (x, y) in enumerate(points):
        board_dist = bfs(x, y)
        for j in range(n):
            tx, ty = positions[j]
            dist[i][j] = board_dist[tx][ty]

    @lru_cache(None)
    def dp(mask, pos, turn):
        if mask == 0:
            return 0
        if turn == 0:
            best = 0
            sub = mask
            while sub:
                i = (sub & -sub).bit_length() - 1
                move_cost = dist[pos][i]
                total = move_cost + dp(mask & ~(1 << i), i, 1)
                if total > best:
                    best = total
                sub &= sub - 1
            return best
        else:
            best = float('inf')
            sub = mask
            while sub:
                i = (sub & -sub).bit_length() - 1
                move_cost = dist[pos][i]
                total = move_cost + dp(mask & ~(1 << i), i, 0)
                if total < best:
                    best = total
                sub &= sub - 1
            return best

    full_mask = (1 << n) - 1
    return dp(full_mask, n, 0)

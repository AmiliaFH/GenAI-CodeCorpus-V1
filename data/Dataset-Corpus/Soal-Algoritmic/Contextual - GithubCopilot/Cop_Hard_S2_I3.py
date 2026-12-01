def solve(kx, ky, positions):
    from collections import deque
    from functools import lru_cache

    n = len(positions)
    sources = [(kx, ky)] + positions
    dist = [[0] * n for _ in range(n + 1)]
    moves = [(2, 1), (2, -1), (-2, 1), (-2, -1), (1, 2), (1, -2), (-1, 2), (-1, -2)]

    for i, (sx, sy) in enumerate(sources):
        d = [[-1] * 50 for _ in range(50)]
        q = deque([(sx, sy)])
        d[sx][sy] = 0
        while q:
            x, y = q.popleft()
            for dx, dy in moves:
                nx, ny = x + dx, y + dy
                if 0 <= nx < 50 and 0 <= ny < 50 and d[nx][ny] == -1:
                    d[nx][ny] = d[x][y] + 1
                    q.append((nx, ny))
        for j, (px, py) in enumerate(positions):
            dist[i][j] = d[px][py]

    full_mask = (1 << n) - 1

    @lru_cache(None)
    def dp(mask, turn, cur):
        if mask == full_mask:
            return 0
        if turn == 0:
            best = -10**9
            for j in range(n):
                if not (mask >> j) & 1:
                    cost = dist[cur][j]
                    val = cost + dp(mask | (1 << j), 1, j + 1)
                    if val > best:
                        best = val
            return best
        best = 10**9
        for j in range(n):
            if not (mask >> j) & 1:
                cost = dist[cur][j]
                val = cost + dp(mask | (1 << j), 0, j + 1)
                if val < best:
                    best = val
        return best

    return dp(0, 0, 0)

def solve(kx, ky, positions):
    from functools import lru_cache
    from collections import deque

    n = len(positions)
    points = [(kx, ky)] + [tuple(p) for p in positions]

    moves = [
        (2, 1), (2, -1), (-2, 1), (-2, -1),
        (1, 2), (1, -2), (-1, 2), (-1, -2)
    ]

    def bfs(sx, sy):
        dist = [[-1] * 50 for _ in range(50)]
        dist[sx][sy] = 0
        q = deque([(sx, sy)])

        while q:
            x, y = q.popleft()
            for dx, dy in moves:
                nx, ny = x + dx, y + dy
                if 0 <= nx < 50 and 0 <= ny < 50 and dist[nx][ny] == -1:
                    dist[nx][ny] = dist[x][y] + 1
                    q.append((nx, ny))
        return dist

    distances = [[0] * n for _ in range(n + 1)]

    all_points = points
    for i, (x, y) in enumerate(all_points):
        d = bfs(x, y)
        for j in range(1, n + 1):
            px, py = all_points[j]
            distances[i][j - 1] = d[px][py]

    @lru_cache(None)
    def dfs(mask, pos):
        if mask == (1 << n) - 1:
            return 0

        if mask.bit_count() % 2 == 0:
            ans = 0
            for i in range(n):
                if not (mask >> i) & 1:
                    ans = max(
                        ans,
                        distances[pos][i] + dfs(mask | (1 << i), i + 1)
                    )
            return ans
        else:
            ans = float("inf")
            for i in range(n):
                if not (mask >> i) & 1:
                    ans = min(
                        ans,
                        distances[pos][i] + dfs(mask | (1 << i), i + 1)
                    )
            return ans

    return dfs(0, 0)
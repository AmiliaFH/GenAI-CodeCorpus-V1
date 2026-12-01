def maxMoves(kx, ky, positions):
    from collections import deque
    from functools import lru_cache

    n = len(positions)
    points = [(kx, ky)] + [tuple(p) for p in positions]

    dirs = [
        (2, 1), (2, -1), (-2, 1), (-2, -1),
        (1, 2), (1, -2), (-1, 2), (-1, -2)
    ]

    def bfs(sx, sy):
        dist = [[-1] * 50 for _ in range(50)]
        q = deque([(sx, sy)])
        dist[sx][sy] = 0

        while q:
            x, y = q.popleft()
            for dx, dy in dirs:
                nx, ny = x + dx, y + dy
                if 0 <= nx < 50 and 0 <= ny < 50 and dist[nx][ny] == -1:
                    dist[nx][ny] = dist[x][y] + 1
                    q.append((nx, ny))
        return dist

    dist = [[0] * (n + 1) for _ in range(n + 1)]
    all_dist = []

    for x, y in points:
        all_dist.append(bfs(x, y))

    for i in range(n + 1):
        for j in range(n + 1):
            dist[i][j] = all_dist[i][points[j][0]][points[j][1]]

    @lru_cache(None)
    def dp(cur, mask, turn):
        if mask == (1 << n) - 1:
            return 0

        if turn == 0:
            ans = 0
            for i in range(n):
                if not (mask >> i) & 1:
                    ans = max(
                        ans,
                        dist[cur][i + 1] + dp(i + 1, mask | (1 << i), 1)
                    )
            return ans
        else:
            ans = float("inf")
            for i in range(n):
                if not (mask >> i) & 1:
                    ans = min(
                        ans,
                        dist[cur][i + 1] + dp(i + 1, mask | (1 << i), 0)
                    )
            return ans

    return dp(0, 0, 0)
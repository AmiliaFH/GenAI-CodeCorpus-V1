def solve(kx, ky, positions):
    from collections import deque
    from functools import cache

    n = len(positions)
    sources = [(kx, ky)] + list(positions)
    board_size = 50
    moves = [(2, 1), (2, -1), (-2, 1), (-2, -1), (1, 2), (1, -2), (-1, 2), (-1, -2)]
    dists = [[0] * (n + 1) for _ in range(n + 1)]

    for i, (sx, sy) in enumerate(sources):
        grid = [[-1] * board_size for _ in range(board_size)]
        dq = deque([(sx, sy)])
        grid[sy][sx] = 0
        while dq:
            x, y = dq.popleft()
            d = grid[y][x]
            for dx, dy in moves:
                nx, ny = x + dx, y + dy
                if 0 <= nx < board_size and 0 <= ny < board_size and grid[ny][nx] == -1:
                    grid[ny][nx] = d + 1
                    dq.append((nx, ny))
        for j, (tx, ty) in enumerate(sources):
            if j > 0:
                dists[i][j] = grid[ty][tx]

    @cache
    def rec(mask, cur, turn):
        if mask == 0:
            return 0
        if turn == 0:
            best = 0
            for j in range(n):
                if mask >> j & 1:
                    cost = dists[cur][j + 1] + rec(mask ^ (1 << j), j + 1, 1)
                    if cost > best:
                        best = cost
            return best
        best = 10**9
        for j in range(n):
            if mask >> j & 1:
                cost = dists[cur][j + 1] + rec(mask ^ (1 << j), j + 1, 0)
                if cost < best:
                    best = cost
        return best

    return rec((1 << n) - 1, 0, 0)

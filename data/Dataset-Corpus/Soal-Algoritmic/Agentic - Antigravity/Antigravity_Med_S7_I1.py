from collections import deque


def shortestDistanceAfterQueries(n, queries):
    adj = [[i + 1] for i in range(n - 1)]
    adj.append([])
    answer = []

    def bfs():
        dist = [-1] * n
        dist[0] = 0
        q = deque([0])
        while q:
            u = q.popleft()
            if u == n - 1:
                return dist[u]
            for v in adj[u]:
                if dist[v] == -1:
                    dist[v] = dist[u] + 1
                    q.append(v)
        return dist[n - 1]

    for u, v in queries:
        adj[u].append(v)
        answer.append(bfs())

    return answer

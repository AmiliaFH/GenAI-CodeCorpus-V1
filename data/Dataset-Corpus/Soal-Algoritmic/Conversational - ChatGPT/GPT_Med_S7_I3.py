def main(n, queries):
    from collections import deque

    graph = [[] for _ in range(n)]
    for i in range(n - 1):
        graph[i].append(i + 1)

    def bfs():
        dist = [-1] * n
        dist[0] = 0
        q = deque([0])

        while q:
            node = q.popleft()
            for nxt in graph[node]:
                if dist[nxt] == -1:
                    dist[nxt] = dist[node] + 1
                    q.append(nxt)

        return dist[n - 1]

    answer = []

    for u, v in queries:
        graph[u].append(v)
        answer.append(bfs())

    return answer
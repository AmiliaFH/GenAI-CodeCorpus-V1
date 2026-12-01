def shortestDistanceAfterQueries(n, queries):
    adj = [[] for _ in range(n)]
    for i in range(n - 1):
        adj[i].append(i + 1)

    answer = []
    for u, v in queries:
        adj[u].append(v)

        dist = [float('inf')] * n
        dist[0] = 0
        for i in range(n):
            if dist[i] == float('inf'):
                continue
            for nxt in adj[i]:
                if dist[i] + 1 < dist[nxt]:
                    dist[nxt] = dist[i] + 1

        answer.append(dist[n - 1])

    return answer

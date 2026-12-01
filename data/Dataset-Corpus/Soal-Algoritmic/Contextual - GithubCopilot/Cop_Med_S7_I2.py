def shortest_path_with_queries(n, queries):
    edges_to = [[] for _ in range(n)]
    answer = []
    for u, v in queries:
        edges_to[v].append(u)
        dist = [float('inf')] * n
        dist[0] = 0
        for i in range(1, n):
            dist[i] = dist[i - 1] + 1
            for u in edges_to[i]:
                dist[i] = min(dist[i], dist[u] + 1)
        answer.append(dist[n - 1])
    return answer

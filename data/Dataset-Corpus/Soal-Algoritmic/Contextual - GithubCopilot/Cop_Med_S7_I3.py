def shortest_path_lengths(n, queries):
    extra_edges = [[] for _ in range(n)]
    answer = []
    INF = n + 1

    for u, v in queries:
        extra_edges[v].append(u)
        dist = [INF] * n
        dist[0] = 0

        for i in range(1, n):
            best = dist[i - 1] + 1
            for src in extra_edges[i]:
                candidate = dist[src] + 1
                if candidate < best:
                    best = candidate
            dist[i] = best

        answer.append(dist[n - 1])

    return answer

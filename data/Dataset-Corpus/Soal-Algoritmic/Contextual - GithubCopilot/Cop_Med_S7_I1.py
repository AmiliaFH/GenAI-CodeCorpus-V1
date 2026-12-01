def shortest_path_after_queries(n, queries):
    inf = 10**9
    graph = [[] for _ in range(n)]
    answer = []
    for u, v in queries:
        graph[u].append(v)
        dist = [inf] * n
        dist[0] = 0
        for x in range(n):
            if dist[x] == inf:
                continue
            if x + 1 < n:
                next_dist = dist[x] + 1
                if next_dist < dist[x + 1]:
                    dist[x + 1] = next_dist
            for y in graph[x]:
                next_dist = dist[x] + 1
                if next_dist < dist[y]:
                    dist[y] = next_dist
        answer.append(dist[n - 1] if dist[n - 1] != inf else -1)
    return answer

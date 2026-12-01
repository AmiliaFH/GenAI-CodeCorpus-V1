from typing import List


def shortestDistanceAfterQueries(n: int, queries: List[List[int]]) -> List[int]:
    incoming = [[] for _ in range(n)]
    for i in range(1, n):
        incoming[i].append(i - 1)

    answer = []
    for u, v in queries:
        incoming[v].append(u)

        dist = [float('inf')] * n
        dist[0] = 0
        for node in range(1, n):
            for pred in incoming[node]:
                if dist[pred] + 1 < dist[node]:
                    dist[node] = dist[pred] + 1

        answer.append(dist[n - 1])

    return answer

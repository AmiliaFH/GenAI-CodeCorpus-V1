def main(n, queries):
    from collections import deque

    graph = [[] for _ in range(n)]
    
    for i in range(n - 1):
        graph[i].append(i + 1)

    def shortest_path():
        dist = [-1] * n
        dist[0] = 0
        queue = deque([0])

        while queue:
            node = queue.popleft()
            if node == n - 1:
                return dist[node]

            for nxt in graph[node]:
                if dist[nxt] == -1:
                    dist[nxt] = dist[node] + 1
                    queue.append(nxt)

        return -1

    answer = []

    for u, v in queries:
        graph[u].append(v)
        answer.append(shortest_path())

    return answer
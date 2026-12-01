def shortest_path_after_queries(n, queries):
    graph = [[] for _ in range(n)]
    
    for i in range(n - 1):
        graph[i].append(i + 1)
    
    def bfs():
        dist = [-1] * n
        dist[0] = 0
        queue = [0]
        head = 0
        
        while head < len(queue):
            node = queue[head]
            head += 1
            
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
        answer.append(bfs())
    
    return answer
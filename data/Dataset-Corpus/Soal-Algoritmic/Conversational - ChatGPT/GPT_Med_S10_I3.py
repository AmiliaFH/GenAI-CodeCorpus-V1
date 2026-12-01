def maxAmount(initialCurrency, pairs1, rates1, pairs2, rates2):
    from collections import defaultdict, deque

    def build_graph(pairs, rates):
        graph = defaultdict(list)
        for (a, b), r in zip(pairs, rates):
            graph[a].append((b, r))
            graph[b].append((a, 1 / r))
        return graph

    def get_values(start, graph):
        values = defaultdict(float)
        values[start] = 1.0
        queue = deque([start])
        visited = {start}

        while queue:
            cur = queue.popleft()
            for nxt, rate in graph[cur]:
                if nxt not in visited:
                    visited.add(nxt)
                    values[nxt] = values[cur] * rate
                    queue.append(nxt)
        return values

    graph1 = build_graph(pairs1, rates1)
    graph2 = build_graph(pairs2, rates2)

    day1 = get_values(initialCurrency, graph1)

    answer = 0.0
    for currency, amount in day1.items():
        day2 = get_values(currency, graph2)
        if initialCurrency in day2:
            answer = max(answer, amount * day2[initialCurrency])

    return answer
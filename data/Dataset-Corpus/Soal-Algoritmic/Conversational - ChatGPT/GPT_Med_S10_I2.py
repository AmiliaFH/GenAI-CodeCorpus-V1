def maxAmount(initialCurrency, pairs1, rates1, pairs2, rates2):
    from collections import defaultdict, deque

    def build_graph(pairs, rates):
        graph = defaultdict(list)
        for (a, b), r in zip(pairs, rates):
            graph[a].append((b, r))
            graph[b].append((a, 1 / r))
        return graph

    def calculate_amounts(start, graph):
        amount = defaultdict(float)
        amount[start] = 1.0
        queue = deque([start])
        while queue:
            cur = queue.popleft()
            for nxt, rate in graph[cur]:
                value = amount[cur] * rate
                if value > amount[nxt]:
                    amount[nxt] = value
                    queue.append(nxt)
        return amount

    graph1 = build_graph(pairs1, rates1)
    graph2 = build_graph(pairs2, rates2)

    day1 = calculate_amounts(initialCurrency, graph1)

    ans = 1.0
    for currency, amount in day1.items():
        day2 = calculate_amounts(currency, graph2)
        ans = max(ans, amount * day2.get(initialCurrency, 0.0))

    return ans
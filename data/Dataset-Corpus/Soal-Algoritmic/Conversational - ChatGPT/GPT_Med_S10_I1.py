def max_amount(initialCurrency, pairs1, rates1, pairs2, rates2):
    from collections import defaultdict, deque

    def build_graph(pairs, rates):
        graph = defaultdict(list)
        for (a, b), r in zip(pairs, rates):
            graph[a].append((b, r))
            graph[b].append((a, 1.0 / r))
        return graph

    def get_all_values(start, graph):
        values = {start: 1.0}
        queue = deque([start])

        while queue:
            cur = queue.popleft()
            for nxt, rate in graph[cur]:
                if nxt not in values:
                    values[nxt] = values[cur] * rate
                    queue.append(nxt)

        return values

    graph1 = build_graph(pairs1, rates1)
    graph2 = build_graph(pairs2, rates2)

    day1_values = get_all_values(initialCurrency, graph1)

    answer = 1.0

    for currency, amount in day1_values.items():
        day2_values = get_all_values(currency, graph2)
        if initialCurrency in day2_values:
            answer = max(answer, amount * day2_values[initialCurrency])

    return answer
def solution(initialCurrency, pairs1, rates1, pairs2, rates2):
    def build_graph(pairs, rates):
        graph = {}
        for (u, v), r in zip(pairs, rates):
            r = float(r)
            graph.setdefault(u, []).append((v, r))
            graph.setdefault(v, []).append((u, 1.0 / r))
        return graph

    def best_values(start, graph):
        best = {start: 1.0}
        stack = [(start, 1.0)]
        while stack:
            cur, value = stack.pop()
            for nxt, rate in graph.get(cur, []):
                new_value = value * rate
                if new_value > best.get(nxt, 0.0):
                    best[nxt] = new_value
                    stack.append((nxt, new_value))
        return best

    graph1 = build_graph(pairs1, rates1)
    day1_best = best_values(initialCurrency, graph1)

    graph2 = build_graph(pairs2, rates2)
    answer = 1.0
    for currency, amount in day1_best.items():
        day2_best = best_values(currency, graph2)
        answer = max(answer, amount * max(day2_best.values()))

    return answer
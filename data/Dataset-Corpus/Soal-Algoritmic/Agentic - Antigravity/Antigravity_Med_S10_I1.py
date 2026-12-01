from collections import defaultdict


def maxAmount(initialCurrency, pairs1, rates1, pairs2, rates2):
    def build_graph(pairs, rates):
        graph = defaultdict(list)
        for (a, b), r in zip(pairs, rates):
            graph[a].append((b, r))
            graph[b].append((a, 1.0 / r))
        return graph

    def compute_rates(graph, start):
        rates = {start: 1.0}
        stack = [start]
        while stack:
            cur = stack.pop()
            for nxt, r in graph[cur]:
                val = rates[cur] * r
                if nxt not in rates or val > rates[nxt]:
                    rates[nxt] = val
                    stack.append(nxt)
        return rates

    graph1 = build_graph(pairs1, rates1)
    graph2 = build_graph(pairs2, rates2)

    day1_rates = compute_rates(graph1, initialCurrency)

    best = 0.0
    for currency, amount in day1_rates.items():
        day2_rates = compute_rates(graph2, currency)
        final_amount = amount * day2_rates.get(initialCurrency, 0.0)
        if final_amount > best:
            best = final_amount

    return best

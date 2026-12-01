from collections import defaultdict


def maxAmount(initialCurrency, pairs1, rates1, pairs2, rates2):
    def build_graph(pairs, rates):
        graph = defaultdict(dict)
        for (start, target), rate in zip(pairs, rates):
            graph[start][target] = rate
            graph[target][start] = 1.0 / rate
        return graph

    def compute_reachable(graph, source):
        amounts = {source: 1.0}
        stack = [source]
        while stack:
            node = stack.pop()
            for neighbor, rate in graph[node].items():
                if neighbor not in amounts:
                    amounts[neighbor] = amounts[node] * rate
                    stack.append(neighbor)
        return amounts

    graph1 = build_graph(pairs1, rates1)
    graph2 = build_graph(pairs2, rates2)

    day1_amounts = compute_reachable(graph1, initialCurrency)
    day2_amounts = compute_reachable(graph2, initialCurrency)

    best = 0.0
    for currency, amount_after_day1 in day1_amounts.items():
        if currency in day2_amounts:
            rate_back = 1.0 / day2_amounts[currency]
            best = max(best, amount_after_day1 * rate_back)

    return best

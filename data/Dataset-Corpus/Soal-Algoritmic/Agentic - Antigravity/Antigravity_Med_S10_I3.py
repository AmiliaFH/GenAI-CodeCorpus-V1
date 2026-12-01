from collections import defaultdict


def maxAmount(initialCurrency, pairs1, rates1, pairs2, rates2):
    def build_rates(pairs, rates):
        graph = defaultdict(dict)
        for (u, v), r in zip(pairs, rates):
            graph[u][v] = r
            graph[v][u] = 1.0 / r
        return graph

    def compute(start, graph):
        best = {start: 1.0}

        def dfs(node, visited):
            for neighbor, rate in graph[node].items():
                if neighbor in visited:
                    continue
                amount = best[node] * rate
                if neighbor not in best or amount > best[neighbor]:
                    best[neighbor] = amount
                visited.add(neighbor)
                dfs(neighbor, visited)
                visited.remove(neighbor)

        dfs(start, {start})
        return best

    graph1 = build_rates(pairs1, rates1)
    graph2 = build_rates(pairs2, rates2)

    day1_results = compute(initialCurrency, graph1)

    best_final = 1.0
    for currency, amount1 in day1_results.items():
        day2_results = compute(currency, graph2)
        if initialCurrency in day2_results:
            total = amount1 * day2_results[initialCurrency]
            if total > best_final:
                best_final = total

    return best_final


if __name__ == "__main__":
    print(maxAmount(
        "EUR",
        [["EUR", "USD"], ["USD", "JPY"]], [2.0, 3.0],
        [["JPY", "USD"], ["USD", "CHF"], ["CHF", "EUR"]], [4.0, 5.0, 6.0]
    ))
    print(maxAmount(
        "NGN",
        [["NGN", "EUR"]], [9.0],
        [["NGN", "EUR"]], [6.0]
    ))
    print(maxAmount(
        "USD",
        [["USD", "EUR"]], [1.0],
        [["EUR", "JPY"]], [10.0]
    ))

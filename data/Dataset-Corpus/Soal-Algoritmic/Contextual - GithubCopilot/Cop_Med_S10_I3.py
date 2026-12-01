def main(initialCurrency, pairs1, rates1, pairs2, rates2):
    from collections import defaultdict

    def build_graph(pairs, rates):
        graph = defaultdict(list)
        for (src, dst), rate in zip(pairs, rates):
            graph[src].append((dst, float(rate)))
            graph[dst].append((src, 1.0 / float(rate)))
        return graph

    def explore_from_start(graph, start):
        amounts = {start: 1.0}

        def dfs(node, current, visited):
            for nxt, mult in graph.get(node, []):
                if nxt in visited:
                    continue
                new_amount = current * mult
                if new_amount > amounts.get(nxt, 0.0):
                    amounts[nxt] = new_amount
                visited.add(nxt)
                dfs(nxt, new_amount, visited)
                visited.remove(nxt)

        dfs(start, 1.0, {start})
        return amounts

    def max_to_target(graph, start, target):
        if start == target:
            return 1.0

        best = 0.0

        def dfs(node, current, visited):
            nonlocal best
            if node == target:
                best = max(best, current)
                return
            for nxt, mult in graph.get(node, []):
                if nxt in visited:
                    continue
                visited.add(nxt)
                dfs(nxt, current * mult, visited)
                visited.remove(nxt)

        dfs(start, 1.0, {start})
        return best

    graph1 = build_graph(pairs1, rates1)
    graph2 = build_graph(pairs2, rates2)
    amounts_after_day1 = explore_from_start(graph1, initialCurrency)

    result = 1.0
    for currency, amount in amounts_after_day1.items():
        candidate = amount * max_to_target(graph2, currency, initialCurrency)
        if candidate > result:
            result = candidate

    return result

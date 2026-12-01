def solve(initialCurrency, pairs1, rates1, pairs2, rates2):
    from collections import defaultdict

    def build_graph(pairs, rates):
        graph = defaultdict(list)
        for (start, target), rate in zip(pairs, rates):
            r = float(rate)
            graph[start].append((target, r))
            graph[target].append((start, 1.0 / r))
        return graph

    def collect_reachable_amounts(graph, start_currency):
        best = {start_currency: 1.0}

        def dfs(currency, amount):
            if amount < best.get(currency, 0.0):
                return
            best[currency] = amount

            for nxt, rate in graph.get(currency, []):
                new_amount = amount * rate
                if new_amount > best.get(nxt, 0.0):
                    best[nxt] = new_amount
                if nxt not in visited:
                    visited.add(nxt)
                    dfs(nxt, new_amount)
                    visited.remove(nxt)

        visited = {start_currency}
        dfs(start_currency, 1.0)
        return best

    def max_amount_back_to_target(graph, start_states, target_currency):
        best_result = 0.0

        def dfs(currency, amount, visited):
            nonlocal best_result
            if currency == target_currency:
                if amount > best_result:
                    best_result = amount
                return

            for nxt, rate in graph.get(currency, []):
                if nxt in visited:
                    continue
                visited.add(nxt)
                dfs(nxt, amount * rate, visited)
                visited.remove(nxt)

        for currency, amount in start_states.items():
            dfs(currency, amount, {currency})

        return best_result

    graph1 = build_graph(pairs1, rates1)
    day1_states = collect_reachable_amounts(graph1, initialCurrency)

    graph2 = build_graph(pairs2, rates2)
    return max_amount_back_to_target(graph2, day1_states, initialCurrency)
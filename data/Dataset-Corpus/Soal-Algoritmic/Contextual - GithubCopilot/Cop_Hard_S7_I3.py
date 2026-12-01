def solution(s: str) -> int:
    n = len(s)
    counts = [0] * 26
    for ch in s:
        counts[ord(ch) - 97] += 1

    best = n
    for f in range(1, n + 1):
        dp = [[float('inf')] * 2 for _ in range(2)]
        dp[0][0] = 0
        for y in range(26):
            next_dp = [[float('inf')] * 2 for _ in range(2)]
            for prev_chosen in (0, 1):
                for any_chosen in (0, 1):
                    cost_so_far = dp[prev_chosen][any_chosen]
                    if cost_so_far == float('inf'):
                        continue
                    prev_surplus = 0
                    if y > 0:
                        prev_surplus = counts[y - 1] if prev_chosen == 0 else max(0, counts[y - 1] - f)

                    # choose y as a target letter
                    same = min(counts[y], f)
                    demand = f - same
                    use_prev = min(prev_surplus, demand)
                    cost_add = prev_surplus - use_prev + demand
                    next_cost = cost_so_far + cost_add
                    next_dp[1][1 if any_chosen or 1 else 0] = min(next_dp[1][1], next_cost)

                    # do not choose y as a target letter
                    cost_add = prev_surplus
                    next_cost = cost_so_far + cost_add
                    next_dp[0][any_chosen] = min(next_dp[0][any_chosen], next_cost)

            dp = next_dp

        # finalize leftover supply from letter 25
        final = float('inf')
        final = min(final, dp[0][1] + counts[25])
        final = min(final, dp[1][1] + max(0, counts[25] - f))
        if final < best:
            best = final
        # small pruning: if all counts and f large, cost only increases
        if best == 0:
            break
    return best

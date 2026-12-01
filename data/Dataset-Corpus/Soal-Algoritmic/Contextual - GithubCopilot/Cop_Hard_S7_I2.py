def solution(s: str) -> int:
    n = len(s)
    counts = [0] * 26
    for ch in s:
        counts[ord(ch) - 97] += 1

    nonzero = [c for c in counts if c]
    if len(set(nonzero)) <= 1:
        return 0

    source_units = []
    for i, c in enumerate(counts):
        source_units.extend([i] * c)

    prefix_sum = [0] * (n + 1)
    for idx, letter in enumerate(source_units, 1):
        prefix_sum[idx] = prefix_sum[idx - 1] + letter

    supply_prefix = [0] * 26
    cum = 0
    for i, c in enumerate(counts):
        cum += c
        supply_prefix[i] = cum

    best = n
    INF = 10**18

    for m in range(1, 27):
        low = max(1, (n - best + m - 1) // m)
        high = (n + best) // m
        if low > high:
            continue

        for f in range(low, high + 1):
            D = m * f
            if D - n > best:
                break

            best_conv = [0] + [INF] * m
            for t in range(26):
                cnt = supply_prefix[t]
                if cnt == 0 and t == 0:
                    # allow selecting a target letter with no available sources
                    pass

                new_conv = [INF] * (m + 1)
                max_j = min(m, t + 1)
                for j in range(max_j, 0, -1):
                    prev_demand = (j - 1) * f
                    used_prev = prev_demand if prev_demand <= cnt else cnt
                    new_demand = prev_demand + f
                    used_new = new_demand if new_demand <= cnt else cnt
                    if used_new > used_prev:
                        cost_inc = (used_new - used_prev) * t - (
                            prefix_sum[used_new] - prefix_sum[used_prev]
                        )
                    else:
                        cost_inc = 0
                    value = best_conv[j - 1] + cost_inc
                    if value < new_conv[j]:
                        new_conv[j] = value

                for j in range(1, max_j + 1):
                    if new_conv[j] < best_conv[j]:
                        best_conv[j] = new_conv[j]

                if max_j >= m and new_conv[m] < INF:
                    used_final = D if D <= cnt else cnt
                    total_cost = new_conv[m] + n + D - 2 * used_final
                    if total_cost < best:
                        best = total_cost
                        if best == 0:
                            return 0

    return best

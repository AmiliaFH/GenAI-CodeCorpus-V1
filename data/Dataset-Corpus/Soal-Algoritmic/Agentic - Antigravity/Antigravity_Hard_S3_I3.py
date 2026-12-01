def minLengthAfterOps(s: str, numOps: int) -> int:
    n = len(s)

    def feasible_k1() -> bool:
        cost0 = sum(1 for i, c in enumerate(s) if c != str(i % 2))
        cost1 = n - cost0
        return min(cost0, cost1) <= numOps

    def feasible(k: int) -> bool:
        cost = 0
        i = 0
        while i < n:
            j = i
            while j < n and s[j] == s[i]:
                j += 1
            run_len = j - i
            cost += run_len // (k + 1)
            if cost > numOps:
                return False
            i = j
        return cost <= numOps

    if feasible_k1():
        return 1

    lo, hi = 2, n
    while lo < hi:
        mid = (lo + hi) // 2
        if feasible(mid):
            hi = mid
        else:
            lo = mid + 1
    return lo

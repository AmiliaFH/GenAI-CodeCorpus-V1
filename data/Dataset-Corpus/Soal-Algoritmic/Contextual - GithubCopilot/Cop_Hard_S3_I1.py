def minimize_longest_substring(s: str, numOps: int) -> int:
    n = len(s)
    if n <= 1 or numOps >= n:
        return 1

    def can_reduce_to(max_len: int) -> bool:
        inf = n + 1
        prev = [[inf] * (max_len + 1) for _ in range(2)]
        prev[0][1] = 0 if s[0] == "0" else 1
        prev[1][1] = 0 if s[0] == "1" else 1

        for i in range(1, n):
            cur = [[inf] * (max_len + 1) for _ in range(2)]
            bit = 1 if s[i] == "1" else 0
            for ch in (0, 1):
                flip_cost = 0 if ch == bit else 1
                for length in range(1, max_len + 1):
                    cost = prev[ch][length]
                    if cost > numOps:
                        continue
                    if length < max_len:
                        next_cost = cost + flip_cost
                        if next_cost < cur[ch][length + 1]:
                            cur[ch][length + 1] = next_cost
                    other = 1 - ch
                    next_cost = cost + flip_cost
                    if next_cost < cur[other][1]:
                        cur[other][1] = next_cost
            prev = cur
            if min(min(row[1:]) for row in prev) > numOps:
                return False

        return min(min(row[1:]) for row in prev) <= numOps

    left, right = 1, n
    while left < right:
        mid = (left + right) // 2
        if can_reduce_to(mid):
            right = mid
        else:
            left = mid + 1
    return left
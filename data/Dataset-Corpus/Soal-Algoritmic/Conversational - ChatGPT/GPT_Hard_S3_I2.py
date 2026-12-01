def minLength(s: str, numOps: int) -> int:
    n = len(s)

    def can(limit: int) -> bool:
        INF = 10**9

        # dp[last_char][run_length]
        dp = [[INF] * (limit + 1) for _ in range(2)]

        for c in range(2):
            dp[c][1] = 0 if int(s[0]) == c else 1

        for i in range(1, n):
            ndp = [[INF] * (limit + 1) for _ in range(2)]
            original = int(s[i])

            for last in range(2):
                for length in range(1, limit + 1):
                    if dp[last][length] == INF:
                        continue

                    # Keep current character
                    cost = dp[last][length] + (original != last)
                    if length < limit:
                        if cost < ndp[last][length + 1]:
                            ndp[last][length + 1] = cost

                    # Flip to other character
                    other = 1 - last
                    cost = dp[last][length] + (original != other)
                    if cost < ndp[other][1]:
                        ndp[other][1] = cost

            dp = ndp

        return min(min(row) for row in dp) <= numOps

    left, right = 1, n
    ans = n

    while left <= right:
        mid = (left + right) // 2
        if can(mid):
            ans = mid
            right = mid - 1
        else:
            left = mid + 1

    return ans
def solve(s, numOps):
    n = len(s)

    def can(limit):
        if limit == 0:
            return False

        INF = 10**9

        dp = [[INF] * (limit + 1) for _ in range(2)]

        first = int(s[0])
        dp[first][1] = 0
        dp[1 - first][1] = 1

        for i in range(1, n):
            ndp = [[INF] * (limit + 1) for _ in range(2)]
            cur = int(s[i])

            for ch in range(2):
                for length in range(1, limit + 1):
                    cost = dp[ch][length]
                    if cost == INF:
                        continue

                    # Keep the same character
                    if length < limit:
                        ndp[ch][length + 1] = min(
                            ndp[ch][length + 1],
                            cost + (ch != cur)
                        )

                    # Flip character
                    ndp[1 - ch][1] = min(
                        ndp[1 - ch][1],
                        cost + ((1 - ch) != cur)
                    )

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
def solve(s, numOps):
    n = len(s)

    def can(limit):
        inf = 10**9

        # dp[char][run_length] = minimum flips
        dp = [[inf] * (limit + 1) for _ in range(2)]

        first = int(s[0])
        dp[first][1] = 0
        dp[1 - first][1] = 1

        for i in range(1, n):
            ndp = [[inf] * (limit + 1) for _ in range(2)]
            cur = int(s[i])

            for c in range(2):
                for length in range(1, limit + 1):
                    cost = dp[c][length]
                    if cost == inf:
                        continue

                    # Keep the same character
                    if length < limit:
                        ndp[c][length + 1] = min(ndp[c][length + 1], cost + (cur != c))

                    # Flip/change character to the other one
                    ndp[1 - c][1] = min(ndp[1 - c][1], cost + (cur != (1 - c)))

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
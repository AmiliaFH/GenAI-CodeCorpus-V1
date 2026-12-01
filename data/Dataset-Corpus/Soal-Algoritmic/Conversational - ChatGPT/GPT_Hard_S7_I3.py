def min_operations(s: str) -> int:
    from collections import Counter

    cnt = [0] * 26
    for ch in s:
        cnt[ord(ch) - 97] += 1

    n = len(s)
    max_freq = max(cnt)
    INF = 10**18
    answer = n  # Delete every character.

    for k in range(1, max_freq + 1):
        # dp0[x]: minimum cost after current position, with no target
        # character selected yet and x characters carried to the next letter.
        # dp1[x]: same, but at least one target character has been selected.
        dp0 = [INF] * (n + 1)
        dp1 = [INF] * (n + 1)
        dp0[0] = 0

        for c in cnt:
            # Suffix minima of dp[x] + x, used by both transitions.
            suffix0 = [INF] * (n + 2)
            suffix1 = [INF] * (n + 2)

            for x in range(n, -1, -1):
                suffix0[x] = min(suffix0[x + 1], dp0[x] + x)
                suffix1[x] = min(suffix1[x + 1], dp1[x] + x)

            ndp0 = [INF] * (n + 1)
            ndp1 = [INF] * (n + 1)

            for y in range(n + 1):
                # Do not select this character.
                threshold = max(0, y - c)
                if threshold <= n:
                    base0 = suffix0[threshold] + c
                    base1 = suffix1[threshold] + c
                    ndp0[y] = base0
                    ndp1[y] = base1

                # Select this character as a target with frequency k.
                # For y > 0, we must have c + x >= k + y.
                threshold = max(0, k + y - c)

                if threshold <= n:
                    if y == 0:
                        # Either c + x >= k (surplus can be carried/deleted),
                        # or c + x < k (missing characters are inserted).
                        best = INF

                        if k >= c:
                            x_limit = min(n, k - c - 1)
                            if x_limit >= 0:
                                best = min(
                                    best,
                                    min(dp0[:x_limit + 1] or [INF]) + k - c
                                )
                                best = min(
                                    best,
                                    min(dp1[:x_limit + 1] or [INF]) + k - c
                                )

                        if k - c <= n:
                            threshold2 = max(0, k - c)
                            best = min(best, suffix0[threshold2] + c - k)
                            best = min(best, suffix1[threshold2] + c - k)

                        # Starting the good string here.
                        if k >= c:
                            x_limit = min(n, k - c - 1)
                            if x_limit >= 0:
                                best = min(best, k - c)

                        if k - c <= n:
                            best = min(best, suffix0[max(0, k - c)] + c - k)

                        ndp1[y] = min(ndp1[y], best)

                    else:
                        # Only possible when enough characters exist to
                        # satisfy the target and carry y characters onward.
                        if threshold <= n:
                            ndp1[y] = min(
                                ndp1[y],
                                suffix0[threshold] + c - k,
                                suffix1[threshold] + c - k
                            )

            dp0, dp1 = ndp0, ndp1

        # Any characters carried past 'z' must be deleted.
        answer = min(answer, min(dp1[x] + x for x in range(n + 1)))

    return answer
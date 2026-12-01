def solution(s: str) -> int:
    counts = [0] * 26
    for ch in s:
        counts[ord(ch) - 97] += 1

    n = len(s)
    best = n
    max_k = min(26, n)

    for k in range(1, max_k + 1):
        max_f = (n + k - 1) // k
        for f in range(1, max_f + 1):
            inf = 10**9
            dp0 = [inf] * (k + 1)
            dp1 = [inf] * (k + 1)
            dp0[0] = 0

            for i in range(26):
                nxt0 = [inf] * (k + 1)
                nxt1 = [inf] * (k + 1)
                ci = counts[i]

                if i == 0:
                    prev_shiftable0 = 0
                    prev_shiftable1 = 0
                else:
                    cprev = counts[i - 1]
                    prev_shiftable0 = cprev
                    prev_shiftable1 = cprev - f
                    if prev_shiftable1 < 0:
                        prev_shiftable1 = 0

                limit = min(k, i) + 1
                for j in range(limit):
                    cur0 = dp0[j]
                    if cur0 < inf:
                        if cur0 < nxt0[j]:
                            nxt0[j] = cur0
                        if j < k:
                            direct = ci if ci < f else f
                            deficit = f - direct
                            shift = prev_shiftable0 if prev_shiftable0 < deficit else deficit
                            residual = deficit - shift
                            val = cur0 - direct + residual
                            if val < nxt1[j + 1]:
                                nxt1[j + 1] = val

                    cur1 = dp1[j]
                    if cur1 < inf:
                        if cur1 < nxt0[j]:
                            nxt0[j] = cur1
                        if j < k:
                            direct = ci if ci < f else f
                            deficit = f - direct
                            shift = prev_shiftable1 if prev_shiftable1 < deficit else deficit
                            residual = deficit - shift
                            val = cur1 - direct + residual
                            if val < nxt1[j + 1]:
                                nxt1[j + 1] = val

                dp0 = nxt0
                dp1 = nxt1

            best_for_kf = dp0[k] if dp0[k] < dp1[k] else dp1[k]
            cost = n + best_for_kf
            if cost < best:
                best = cost

    return best

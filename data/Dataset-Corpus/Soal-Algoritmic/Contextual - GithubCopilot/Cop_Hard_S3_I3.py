def main(s: str, numOps: int) -> int:
    n = len(s)

    def feasible(L: int) -> bool:
        inf_local = n + 1
        dp0 = [inf_local] * (L + 1)
        dp1 = [inf_local] * (L + 1)
        bit0 = 0 if s[0] == '0' else 1
        dp0[1] = int(bit0 != 0)
        dp1[1] = int(bit0 != 1)

        for i in range(1, n):
            b = 0 if s[i] == '0' else 1
            nxt0 = [inf_local] * (L + 1)
            nxt1 = [inf_local] * (L + 1)
            flip0 = int(b != 0)
            flip1 = int(b != 1)

            for l in range(1, L + 1):
                v = dp0[l]
                if v < inf_local:
                    if l < L:
                        nxt0[l + 1] = min(nxt0[l + 1], v + flip0)
                    nxt1[1] = min(nxt1[1], v + flip1)

                v = dp1[l]
                if v < inf_local:
                    if l < L:
                        nxt1[l + 1] = min(nxt1[l + 1], v + flip1)
                    nxt0[1] = min(nxt0[1], v + flip0)

            dp0, dp1 = nxt0, nxt1

        best = min(min(dp0[1:]), min(dp1[1:]))
        return best <= numOps

    low, high = 1, n
    ans = n
    while low <= high:
        mid = (low + high) // 2
        if feasible(mid):
            ans = mid
            high = mid - 1
        else:
            low = mid + 1

    return ans

def minLength(s: str, numOps: int) -> int:
    n = len(s)

    def check(limit: int) -> bool:
        if limit == 1:
            cnt0 = sum(1 for i, c in enumerate(s) if int(c) != i % 2)
            cnt1 = n - cnt0
            return min(cnt0, cnt1) <= numOps
        else:
            total = 0
            run = 1
            for i in range(1, n + 1):
                if i < n and s[i] == s[i - 1]:
                    run += 1
                else:
                    total += run // (limit + 1)
                    run = 1
            return total <= numOps

    lo, hi = 1, n
    while lo < hi:
        mid = (lo + hi) // 2
        if check(mid):
            hi = mid
        else:
            lo = mid + 1
    return lo


if __name__ == "__main__":
    print(minLength("000001", 1))
    print(minLength("0000", 2))
    print(minLength("0101", 0))

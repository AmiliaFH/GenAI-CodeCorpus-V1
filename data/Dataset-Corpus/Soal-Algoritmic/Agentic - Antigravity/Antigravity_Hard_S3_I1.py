class Solution:
    def minLength(self, s: str, numOps: int) -> int:
        n = len(s)

        def can(limit: int) -> bool:
            if limit == 0:
                return False
            if limit == 1:
                cost_start_zero = 0
                cost_start_one = 0
                for i, ch in enumerate(s):
                    expected_if_zero = '0' if i % 2 == 0 else '1'
                    if ch == expected_if_zero:
                        cost_start_one += 1
                    else:
                        cost_start_zero += 1
                return min(cost_start_zero, cost_start_one) <= numOps
            else:
                total = 0
                i = 0
                while i < n:
                    j = i
                    while j < n and s[j] == s[i]:
                        j += 1
                    run_len = j - i
                    total += run_len // (limit + 1)
                    if total > numOps:
                        return False
                    i = j
                return total <= numOps

        lo, hi = 1, n
        while lo < hi:
            mid = (lo + hi) // 2
            if can(mid):
                hi = mid
            else:
                lo = mid + 1
        return lo


def main():
    test_cases = [
        ("000001", 1),
        ("0000", 2),
        ("0101", 0),
    ]
    solver = Solution()
    for s, numOps in test_cases:
        result = solver.minLength(s, numOps)
        print(f's = "{s}", numOps = {numOps} -> {result}')


if __name__ == "__main__":
    main()

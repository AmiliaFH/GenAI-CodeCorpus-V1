def main(n: int, k: int) -> int:
    from math import factorial
    from collections import Counter

    def count_permutations(cnt):
        total = factorial(n)
        for c in cnt:
            total //= factorial(c)

        if cnt[0] == 0:
            return total

        cnt[0] -= 1
        leading_zero = factorial(n - 1)
        for c in cnt:
            leading_zero //= factorial(c)
        cnt[0] += 1

        return total - leading_zero

    half_len = (n + 1) // 2
    start = 10 ** (half_len - 1)
    end = 10 ** half_len

    patterns = set()

    for x in range(start, end):
        s = str(x)
        if n % 2 == 0:
            pal = s + s[::-1]
        else:
            pal = s + s[-2::-1]

        if int(pal) % k == 0:
            cnt = [0] * 10
            for ch in pal:
                cnt[ord(ch) - 48] += 1
            patterns.add(tuple(cnt))

    ans = 0
    for cnt in patterns:
        ans += count_permutations(list(cnt))

    return ans
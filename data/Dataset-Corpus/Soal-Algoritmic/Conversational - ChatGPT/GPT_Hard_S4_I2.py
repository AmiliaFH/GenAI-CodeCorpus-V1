def countGoodIntegers(n, k):
    from math import factorial

    good_counts = set()

    half = (n + 1) // 2
    start = 10 ** (half - 1)
    end = 10 ** half

    for x in range(start, end):
        s = str(x)
        if n % 2 == 0:
            p = s + s[::-1]
        else:
            p = s + s[-2::-1]

        if int(p) % k == 0:
            cnt = [0] * 10
            for ch in p:
                cnt[ord(ch) - 48] += 1
            good_counts.add(tuple(cnt))

    fact = [1] * (n + 1)
    for i in range(1, n + 1):
        fact[i] = fact[i - 1] * i

    ans = 0

    for cnt in good_counts:
        total = fact[n]
        for c in cnt:
            total //= fact[c]

        if cnt[0] > 0:
            leading_zero = fact[n - 1]
            leading_zero //= fact[cnt[0] - 1]
            for i in range(1, 10):
                leading_zero //= fact[cnt[i]]
            total -= leading_zero

        ans += total

    return ans
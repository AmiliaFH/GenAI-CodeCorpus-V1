def largest_k_palindromic(n: int, k: int) -> str:
    m = (n + 1) // 2

    powers = [1] * n
    for i in range(1, n):
        powers[i] = powers[i - 1] * 10 % k

    coeff = [0] * m
    for i in range(m):
        j = n - 1 - i
        coeff[i] = powers[i] if i == j else (powers[i] + powers[j]) % k

    # dp[i] is a bitmask of remainders achievable by positions i..m-1.
    dp = [0] * (m + 1)
    dp[m] = 1  # remainder 0

    for i in range(m - 1, -1, -1):
        c = coeff[i]
        mask = 0
        start = 1 if i == 0 else 0

        for d in range(start, 10):
            shift = (d * c) % k
            nxt = dp[i + 1]
            for r in range(k):
                if nxt & (1 << r):
                    mask |= 1 << ((r + shift) % k)

        dp[i] = mask

    result = ['0'] * n
    remainder = 0

    for i in range(m):
        start = 1 if i == 0 else 0
        c = coeff[i]

        for d in range(9, start - 1, -1):
            new_remainder = (remainder + d * c) % k

            # Check whether the remaining positions can complete
            # the number to a remainder of 0.
            needed = (-new_remainder) % k
            if dp[i + 1] & (1 << needed):
                result[i] = str(d)
                result[n - 1 - i] = str(d)
                remainder = new_remainder
                break

    return ''.join(result)
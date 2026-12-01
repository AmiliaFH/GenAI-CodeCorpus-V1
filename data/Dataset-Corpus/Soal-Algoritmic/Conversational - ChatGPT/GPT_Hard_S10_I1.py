def largest_k_palindromic(n: int, k: int) -> str:
    half = (n + 1) // 2

    pow10 = [1] * n
    for i in range(1, n):
        pow10[i] = pow10[i - 1] * 10 % k

    coeff = [0] * half
    for i in range(half):
        j = n - 1 - i
        coeff[i] = (pow10[i] + (pow10[j] if i != j else 0)) % k

    # dp[i][r] = whether positions i..half-1 can produce remainder r
    dp = [bytearray(k) for _ in range(half + 1)]
    dp[half][0] = 1

    for i in range(half - 1, -1, -1):
        c = coeff[i]
        for r in range(k):
            for d in range(10):
                if dp[i + 1][(r - d * c) % k]:
                    dp[i][r] = 1
                    break

    digits = []
    remainder = 0

    for i in range(half):
        start = 1 if i == 0 else 0
        c = coeff[i]

        for d in range(9, start - 1, -1):
            new_remainder = (remainder + d * c) % k
            if dp[i + 1][(-new_remainder) % k]:
                digits.append(str(d))
                remainder = new_remainder
                break

    left = ''.join(digits)
    if n % 2:
        return left + left[-2::-1]
    return left + left[::-1]
def largest_k_palindromic(n: int, k: int) -> str:
    weights = []
    mod = 1 % k
    p10 = [1 % k]

    for _ in range(n):
        p10.append(p10[-1] * 10 % k)

    for i in range(n // 2):
        weights.append((p10[i] + p10[n - 1 - i]) % k)

    if n % 2:
        weights.append(p10[n // 2])

    m = len(weights)

    # suffix[i] is a bitmask of remainders achievable using positions i..m-1.
    suffix = [0] * (m + 1)
    suffix[m] = 1  # remainder 0

    for i in range(m - 1, -1, -1):
        w = weights[i]
        mask = 0
        for d in range(10):
            add = (d * w) % k
            prev = suffix[i + 1]
            for r in range(k):
                if prev & (1 << r):
                    mask |= 1 << ((r + add) % k)
        suffix[i] = mask

    result = ['0'] * n
    remainder = 0

    for i, w in enumerate(weights):
        start = 9
        if i == 0:
            start = 9

        chosen = 0
        for d in range(start, -1, -1):
            if i == 0 and d == 0:
                continue

            new_remainder = (remainder + d * w) % k
            needed = (-new_remainder) % k

            if suffix[i + 1] & (1 << needed):
                chosen = d
                remainder = new_remainder
                break

        if i < n // 2:
            result[i] = str(chosen)
            result[n - 1 - i] = str(chosen)
        else:
            result[i] = str(chosen)

    return ''.join(result)
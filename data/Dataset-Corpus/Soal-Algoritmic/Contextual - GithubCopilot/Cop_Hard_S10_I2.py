def solution(n: int, k: int) -> str:
    if k == 1:
        return "9" * n
    half = (n + 1) // 2
    pow10 = [1] * n
    for i in range(1, n):
        pow10[i] = (pow10[i - 1] * 10) % k
    coeff = [0] * half
    for i in range(half):
        j = n - 1 - i
        if i == j:
            coeff[i] = pow10[i] % k
        else:
            coeff[i] = (pow10[i] + pow10[j]) % k
    possible = [0] * (half + 1)
    possible[half] = 1
    full_mask = (1 << k) - 1
    for i in range(half - 1, -1, -1):
        mask = 0
        start = 1 if i == 0 and n > 1 else 0
        for d in range(start, 10):
            add = (d * coeff[i]) % k
            next_mask = possible[i + 1]
            for r in range(k):
                if (next_mask >> r) & 1:
                    mask |= 1 << ((r + add) % k)
            if mask == full_mask:
                break
        possible[i] = mask
    if not possible[0] & 1:
        return ""
    result = []
    rem = 0
    for i in range(half):
        start = 9
        end = 0 if i == 0 and n > 1 else -1
        step = -1
        for d in range(start, end, step):
            next_rem = (rem + d * coeff[i]) % k
            need = (-next_rem) % k
            if (possible[i + 1] >> need) & 1:
                result.append(str(d))
                rem = next_rem
                break
    return "".join(result + result[: n // 2][::-1])
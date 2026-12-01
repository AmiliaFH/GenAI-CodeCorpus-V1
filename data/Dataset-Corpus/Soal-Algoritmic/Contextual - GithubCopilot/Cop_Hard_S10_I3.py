def solution(n: int, k: int) -> str:
    if n <= 0 or k <= 0:
        return ""
    h = (n + 1) // 2
    pow10 = [0] * n
    pow10[0] = 1 % k
    for i in range(1, n):
        pow10[i] = (pow10[i - 1] * 10) % k
    coeff = [0] * h
    for p in range(h):
        q = n - 1 - p
        if p == q:
            coeff[p] = pow10[q] % k
        else:
            coeff[p] = (pow10[q] + pow10[p]) % k
    suffix_reach = [[False] * k for _ in range(h + 1)]
    suffix_reach[h][0] = True
    for pos in range(h - 1, -1, -1):
        c = coeff[pos] % k
        next_row = suffix_reach[pos + 1]
        row = suffix_reach[pos]
        for r in range(k):
            if next_row[r]:
                for d in range(10):
                    row[(r + c * d) % k] = True
    res_digits = [0] * h
    cur_mod = 0
    for pos in range(0, h):
        start = 1 if pos == 0 else 0
        placed = False
        for d in range(9, start - 1, -1):
            new_mod = (cur_mod + coeff[pos] * d) % k
            need = (-new_mod) % k
            if suffix_reach[pos + 1][need]:
                res_digits[pos] = d
                cur_mod = new_mod
                placed = True
                break
        if not placed:
            return ""
    left = "".join(str(d) for d in res_digits)
    if n % 2 == 1:
        right = left[:-1][::-1]
    else:
        right = left[::-1]
    return left + right

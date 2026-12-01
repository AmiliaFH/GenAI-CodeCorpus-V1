def largest_k_palindromic(n: int, k: int) -> str:
    h = (n + 1) // 2
    is_odd = n % 2 == 1

    weights = []
    for i in range(h):
        if is_odd and i == h - 1:
            w = pow(10, i, k)
        else:
            w = (pow(10, i, k) + pow(10, n - 1 - i, k)) % k
        weights.append(w)

    achievable = [None] * (h + 1)
    achievable[h] = {0}
    for i in range(h - 1, -1, -1):
        w = weights[i]
        nxt = achievable[i + 1]
        s = set()
        for d in range(10):
            dw = (d * w) % k
            for r in nxt:
                s.add((dw + r) % k)
        achievable[i] = s

    digits = [0] * h
    running = 0
    for i in range(h):
        w = weights[i]
        start = 1 if i == 0 else 0
        nxt = achievable[i + 1]
        chosen = None
        for d in range(9, start - 1, -1):
            need = (-(running + d * w)) % k
            if need in nxt:
                chosen = d
                break
        digits[i] = chosen
        running = (running + chosen * w) % k

    mirror = digits[:-1][::-1] if is_odd else digits[::-1]
    result = digits + mirror
    return ''.join(map(str, result))


def main():
    n, k = 3, 5
    print(largest_k_palindromic(n, k))

    n, k = 1, 4
    print(largest_k_palindromic(n, k))

    n, k = 5, 6
    print(largest_k_palindromic(n, k))


if __name__ == "__main__":
    main()

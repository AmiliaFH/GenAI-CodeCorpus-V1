from math import factorial


def count_good_integers(n, k):
    if n == 1:
        return sum(1 for d in range(1, 10) if d % k == 0)

    half_len = n // 2
    odd = n % 2 == 1
    valid_signatures = set()

    def add_signature(s):
        counts = [0] * 10
        for ch in s:
            counts[ord(ch) - 48] += 1
        valid_signatures.add(tuple(counts))

    if odd:
        start = 10 ** (half_len - 1) if half_len else 0
        end = 10 ** half_len
        if half_len == 0:
            for mid in range(1, 10):
                if mid % k == 0:
                    add_signature(str(mid))
        else:
            for left in range(start, end):
                left_str = str(left).zfill(half_len)
                if left_str[0] == "0":
                    continue
                for mid in range(10):
                    pal = left_str + str(mid) + left_str[::-1]
                    if int(pal) % k == 0:
                        add_signature(pal)
    else:
        start = 10 ** (half_len - 1)
        end = 10 ** half_len
        for left in range(start, end):
            left_str = str(left)
            pal = left_str + left_str[::-1]
            if int(pal) % k == 0:
                add_signature(pal)

    fact = [factorial(i) for i in range(n + 1)]
    result = 0
    for signature in valid_signatures:
        total = fact[n]
        for c in signature:
            total //= fact[c]
        if signature[0] > 0:
            denom = fact[signature[0] - 1]
            for c in signature[1:]:
                denom *= fact[c]
            result += total - fact[n - 1] // denom
        else:
            result += total
    return result

from itertools import product


def count_good_integers(n, k):
    half_len = (n + 1) // 2
    valid_counts = set()
    digits = "0123456789"

    for first in "123456789":
        if half_len == 1:
            half = first
            pal = half if n == 1 else half + half[:-1][::-1]
            if int(pal) % k == 0:
                counts = [0] * 10
                for ch in pal:
                    counts[ord(ch) - 48] += 1
                valid_counts.add(tuple(counts))
        else:
            for tail in product(digits, repeat=half_len - 1):
                half = first + "".join(tail)
                pal = half + half[:-1][::-1] if n % 2 else half + half[::-1]
                if int(pal) % k == 0:
                    counts = [0] * 10
                    for ch in pal:
                        counts[ord(ch) - 48] += 1
                    valid_counts.add(tuple(counts))

    factorial = [1] * (n + 1)
    for i in range(1, n + 1):
        factorial[i] = factorial[i - 1] * i

    total = 0
    for counts in valid_counts:
        perm = factorial[n]
        for c in counts:
            perm //= factorial[c]

        if counts[0] > 0:
            zero_perm = factorial[n - 1]
            zero_perm //= factorial[counts[0] - 1]
            for c in counts[1:]:
                zero_perm //= factorial[c]
            perm -= zero_perm

        total += perm

    return total

from math import factorial


def countGoodIntegers(n: int, k: int) -> int:
    half_len = (n + 1) // 2
    start = 0 if half_len == 1 else 10 ** (half_len - 1)
    end = 10 ** half_len

    seen = set()
    total_good = 0

    for half in range(start, end):
        s = str(half)
        full = s + s[::-1] if n % 2 == 0 else s + s[-2::-1]

        if int(full) % k != 0:
            continue

        key = tuple(sorted(full))
        if key in seen:
            continue
        seen.add(key)

        cnt = [0] * 10
        for ch in full:
            cnt[int(ch)] += 1

        total_perm = factorial(n)
        for c in cnt:
            total_perm //= factorial(c)

        if cnt[0] > 0:
            cnt[0] -= 1
            lead_zero_perm = factorial(n - 1)
            for c in cnt:
                lead_zero_perm //= factorial(c)
            cnt[0] += 1
            total_perm -= lead_zero_perm

        total_good += total_perm

    return total_good


def main():
    print(countGoodIntegers(3, 5))
    print(countGoodIntegers(1, 4))
    print(countGoodIntegers(5, 6))


if __name__ == "__main__":
    main()

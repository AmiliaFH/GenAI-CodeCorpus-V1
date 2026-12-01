from math import factorial


def count_good_integers(n: int, k: int) -> int:
    def count_arrangements(digits):
        cnt = [0] * 10
        for d in digits:
            cnt[d] += 1

        total = factorial(n)
        for c in cnt:
            total //= factorial(c)

        if cnt[0] == 0:
            return total

        cnt[0] -= 1
        leading_zero = factorial(n - 1)
        for c in cnt:
            leading_zero //= factorial(c)

        return total - leading_zero

    half = (n + 1) // 2
    start = 10 ** (half - 1) if half > 1 else 0
    end = 10 ** half

    seen = set()
    result = 0

    for h in range(start, end):
        s = str(h)
        pal = s + s[::-1] if n % 2 == 0 else s + s[-2::-1]

        if int(pal) % k != 0:
            continue

        key = tuple(sorted(pal))
        if key in seen:
            continue
        seen.add(key)

        result += count_arrangements([int(c) for c in pal])

    return result


def main():
    print(count_good_integers(3, 5))
    print(count_good_integers(1, 4))
    print(count_good_integers(5, 6))


if __name__ == "__main__":
    main()

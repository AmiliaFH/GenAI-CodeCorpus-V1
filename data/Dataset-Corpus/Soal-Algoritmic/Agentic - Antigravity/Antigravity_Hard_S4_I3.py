from math import factorial


def countGoodIntegers(n: int, k: int) -> int:
    seen = set()
    half = (n + 1) // 2
    start = 10 ** (half - 1)
    end = 10 ** half

    for i in range(start, end):
        s = str(i)
        pal = s + s[::-1] if n % 2 == 0 else s + s[-2::-1]
        if int(pal) % k == 0:
            seen.add(tuple(sorted(pal)))

    total = 0
    for digits in seen:
        cnt = [0] * 10
        for d in digits:
            cnt[int(d)] += 1

        perms = factorial(n)
        for c in cnt:
            perms //= factorial(c)

        if cnt[0] > 0:
            cnt[0] -= 1
            perms_leading_zero = factorial(n - 1)
            for c in cnt:
                perms_leading_zero //= factorial(c)
            perms -= perms_leading_zero

        total += perms

    return total


if __name__ == "__main__":
    print(countGoodIntegers(3, 5))
    print(countGoodIntegers(1, 4))
    print(countGoodIntegers(5, 6))

def smallestNumber(n: int, t: int) -> int:
    def digit_product(x):
        prod = 1
        while x:
            prod *= x % 10
            x //= 10
        return prod

    while digit_product(n) % t != 0:
        n += 1
    return n
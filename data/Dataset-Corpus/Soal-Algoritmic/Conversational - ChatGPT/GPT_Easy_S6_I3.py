def smallestNumber(n: int, t: int) -> int:
    while True:
        prod = 1
        x = n
        if x == 0:
            prod = 0
        else:
            while x > 0:
                prod *= x % 10
                x //= 10
        if prod % t == 0:
            return n
        n += 1
def smallest_number_with_divisible_digit_product(n: int, t: int) -> int:
    def digit_product(x: int) -> int:
        product = 1
        for ch in str(x):
            product *= int(ch)
        return product

    while digit_product(n) % t != 0:
        n += 1
    return n

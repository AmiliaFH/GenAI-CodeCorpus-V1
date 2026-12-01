def smallest_number_with_digit_product_divisible(n: int, t: int) -> int:
    def digit_product(num: int) -> int:
        product = 1
        for ch in str(num):
            product *= int(ch)
        return product

    candidate = n
    while digit_product(candidate) % t != 0:
        candidate += 1
    return candidate

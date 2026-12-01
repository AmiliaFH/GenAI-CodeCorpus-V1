def main(n: int, t: int) -> int:
    if t == 1:
        return n

    current = n
    while True:
        product = 1
        temp = current
        while temp > 0:
            digit = temp % 10
            product *= digit
            temp //= 10

        if product % t == 0:
            return current

        current += 1

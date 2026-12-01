def main(n: int, t: int) -> int:
    if t == 1:
        return n

    num = n
    while True:
        product = 1
        x = num
        while x > 0:
            digit = x % 10
            product *= digit
            if product % t == 0:
                break
            x //= 10

        if product % t == 0:
            return num
        num += 1

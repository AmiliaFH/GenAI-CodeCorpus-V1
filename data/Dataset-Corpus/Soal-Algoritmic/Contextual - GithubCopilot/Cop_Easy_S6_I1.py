def main(n: int, t: int) -> int:
    num = n

    while True:
        product = 1
        value = num

        while value > 0:
            product *= value % 10
            value //= 10

        if product % t == 0:
            return num

        num += 1

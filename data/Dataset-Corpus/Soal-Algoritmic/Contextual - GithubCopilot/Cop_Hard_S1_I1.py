def alternating_permutation(n: int, k: int):
    from functools import lru_cache

    if n <= 0:
        return []

    odd_count = (n + 1) // 2
    even_count = n // 2

    @lru_cache(None)
    def count_ways(odd_left: int, even_left: int, prev_parity: int) -> int:
        if odd_left == 0 and even_left == 0:
            return 1
        if prev_parity == 1:
            if even_left == 0:
                return 0
            return even_left * count_ways(odd_left, even_left - 1, 0)
        if prev_parity == 0:
            if odd_left == 0:
                return 0
            return odd_left * count_ways(odd_left - 1, even_left, 1)
        total = 0
        if odd_left > 0:
            total += odd_left * count_ways(odd_left - 1, even_left, 1)
        if even_left > 0:
            total += even_left * count_ways(odd_left, even_left - 1, 0)
        return total

    total = count_ways(odd_count, even_count, -1)
    if k > total:
        return []

    used = [False] * (n + 1)
    ans = []
    odd_left = odd_count
    even_left = even_count
    prev_parity = -1

    for _ in range(n):
        for value in range(1, n + 1):
            if used[value]:
                continue

            parity = value % 2
            if prev_parity == 1 and parity != 0:
                continue
            if prev_parity == 0 and parity != 1:
                continue

            next_odd = odd_left - (1 if parity == 1 else 0)
            next_even = even_left - (1 if parity == 0 else 0)
            ways = count_ways(next_odd, next_even, parity)

            if k > ways:
                k -= ways
            else:
                ans.append(value)
                used[value] = True
                odd_left = next_odd
                even_left = next_even
                prev_parity = parity
                break
        else:
            return []

    return ans

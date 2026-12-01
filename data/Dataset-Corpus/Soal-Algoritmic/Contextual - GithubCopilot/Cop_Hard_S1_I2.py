from functools import lru_cache


def main(n: int, k: int):
    if n <= 0:
        return []

    odd_count = (n + 1) // 2
    even_count = n // 2

    @lru_cache(maxsize=None)
    def count_ways(odd_left: int, even_left: int, need_odd: bool) -> int:
        if odd_left == 0 and even_left == 0:
            return 1
        if need_odd:
            if odd_left == 0:
                return 0
            return odd_left * count_ways(odd_left - 1, even_left, False)
        if even_left == 0:
            return 0
        return even_left * count_ways(odd_left, even_left - 1, True)

    total_count = 0
    if odd_count > 0:
        total_count += odd_count * count_ways(odd_count - 1, even_count, False)
    if even_count > 0:
        total_count += even_count * count_ways(odd_count, even_count - 1, True)

    if k > total_count:
        return []

    used = [False] * (n + 1)
    result = []
    odd_left = odd_count
    even_left = even_count
    need_odd = None

    for _ in range(n):
        for value in range(1, n + 1):
            if used[value]:
                continue

            if need_odd is not None and (value % 2 == 1) != need_odd:
                continue

            if value % 2 == 1:
                next_odd_left = odd_left - 1
                next_even_left = even_left
                next_need_odd = False
            else:
                next_odd_left = odd_left
                next_even_left = even_left - 1
                next_need_odd = True

            if value % 2 == 1:
                ways = count_ways(next_odd_left, next_even_left, next_need_odd)
            else:
                ways = count_ways(next_odd_left, next_even_left, next_need_odd)

            if ways >= k:
                result.append(value)
                used[value] = True
                if value % 2 == 1:
                    odd_left -= 1
                else:
                    even_left -= 1
                need_odd = not need_odd if need_odd is not None else (value % 2 == 0)
                break

            k -= ways

    return result

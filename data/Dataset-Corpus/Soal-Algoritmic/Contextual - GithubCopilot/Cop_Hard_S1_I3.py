from functools import lru_cache


def solve(n: int, k: int) -> list[int]:
    if n <= 0 or k <= 0:
        return []

    @lru_cache(maxsize=None)
    def count(odd_rem: int, even_rem: int, prev_parity: int) -> int:
        if odd_rem == 0 and even_rem == 0:
            return 1

        if prev_parity == -1:
            total = 0
            if odd_rem > 0:
                total += odd_rem * count(odd_rem - 1, even_rem, 1)
            if even_rem > 0:
                total += even_rem * count(odd_rem, even_rem - 1, 0)
            return total

        if prev_parity == 0:
            if odd_rem == 0:
                return 0
            return odd_rem * count(odd_rem - 1, even_rem, 1)

        if even_rem == 0:
            return 0
        return even_rem * count(odd_rem, even_rem - 1, 0)

    used = [False] * (n + 1)
    ans: list[int] = []
    odd_rem = (n + 1) // 2
    even_rem = n // 2
    prev_parity = -1

    for _ in range(n):
        chosen = None
        for value in range(1, n + 1):
            if used[value]:
                continue

            if prev_parity == -1:
                allowed = True
            elif prev_parity == 0:
                allowed = value % 2 == 1
            else:
                allowed = value % 2 == 0

            if not allowed:
                continue

            if value % 2 == 1:
                next_odd_rem = odd_rem - 1
                next_even_rem = even_rem
                next_prev_parity = 1
            else:
                next_odd_rem = odd_rem
                next_even_rem = even_rem - 1
                next_prev_parity = 0

            ways = count(next_odd_rem, next_even_rem, next_prev_parity)
            if k > ways:
                k -= ways
            else:
                chosen = value
                used[value] = True
                ans.append(value)
                if value % 2 == 1:
                    odd_rem -= 1
                else:
                    even_rem -= 1
                prev_parity = next_prev_parity
                break

        if chosen is None:
            return []

    return ans

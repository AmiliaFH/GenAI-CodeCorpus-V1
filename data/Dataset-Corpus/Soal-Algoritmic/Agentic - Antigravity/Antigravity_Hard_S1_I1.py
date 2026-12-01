from math import factorial
from typing import List


def kthAlternatingPermutation(n: int, k: int) -> List[int]:
    def feasible(a: int, b: int, parity_needed: str) -> bool:
        length = a + b
        if length == 0:
            return True
        hi = (length + 1) // 2
        lo = length // 2
        if parity_needed == 'odd':
            return a == hi and b == lo
        return a == lo and b == hi

    def count_completions(a: int, b: int, parity_needed: str) -> int:
        if a + b == 0:
            return 1
        if not feasible(a, b, parity_needed):
            return 0
        return factorial(a) * factorial(b)

    used = [False] * (n + 1)
    result: List[int] = []
    remaining_odd = (n + 1) // 2
    remaining_even = n // 2
    last_parity = None

    for _ in range(n):
        placed = False
        for c in range(1, n + 1):
            if used[c]:
                continue
            parity = 'odd' if c % 2 == 1 else 'even'
            if last_parity is not None and parity == last_parity:
                continue

            new_odd = remaining_odd - (1 if parity == 'odd' else 0)
            new_even = remaining_even - (1 if parity == 'even' else 0)
            next_parity_needed = 'even' if parity == 'odd' else 'odd'

            cnt = count_completions(new_odd, new_even, next_parity_needed)

            if cnt >= k:
                used[c] = True
                result.append(c)
                remaining_odd, remaining_even = new_odd, new_even
                last_parity = parity
                placed = True
                break
            else:
                k -= cnt

        if not placed:
            return []

    return result


def main():
    print(kthAlternatingPermutation(4, 6))
    print(kthAlternatingPermutation(3, 2))
    print(kthAlternatingPermutation(2, 3))


if __name__ == "__main__":
    main()

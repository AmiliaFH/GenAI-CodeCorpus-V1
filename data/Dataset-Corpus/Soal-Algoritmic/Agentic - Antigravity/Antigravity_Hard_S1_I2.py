from math import factorial
from typing import List


def kth_alternating_permutation(n: int, k: int) -> List[int]:
    odd_count = (n + 1) // 2
    even_count = n // 2

    if n % 2 == 1:
        total = factorial(odd_count) * factorial(even_count)
    else:
        total = 2 * factorial(odd_count) * factorial(even_count)

    if k > total:
        return []

    available = list(range(1, n + 1))
    remaining_odd = odd_count
    remaining_even = even_count
    last_parity = None  # None, 0 (even) or 1 (odd)
    result = []

    for _ in range(n):
        for idx, candidate in enumerate(available):
            parity = candidate % 2

            if last_parity is not None and parity == last_parity:
                continue

            r_odd = remaining_odd - (1 if parity == 1 else 0)
            r_even = remaining_even - (1 if parity == 0 else 0)
            m = r_odd + r_even

            if m == 0:
                cnt = 1
            else:
                next_parity_needed = 1 - parity
                if next_parity_needed == 1:
                    need_odd = (m + 1) // 2
                    need_even = m // 2
                else:
                    need_even = (m + 1) // 2
                    need_odd = m // 2

                if need_odd == r_odd and need_even == r_even:
                    cnt = factorial(r_odd) * factorial(r_even)
                else:
                    cnt = 0

            if cnt >= k:
                result.append(candidate)
                available.pop(idx)
                remaining_odd = r_odd
                remaining_even = r_even
                last_parity = parity
                break
            else:
                k -= cnt
        else:
            return []

    return result


def main():
    test_cases = [
        (4, 6, [3, 4, 1, 2]),
        (3, 2, [3, 2, 1]),
        (2, 3, []),
    ]

    for n, k, expected in test_cases:
        output = kth_alternating_permutation(n, k)
        status = "OK" if output == expected else "FAIL"
        print(f"n={n}, k={k} -> {output} (expected {expected}) [{status}]")


if __name__ == "__main__":
    main()

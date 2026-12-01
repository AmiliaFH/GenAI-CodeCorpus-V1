from math import factorial
from typing import List


def kthAlternatingPermutation(n: int, k: int) -> List[int]:
    fact = [factorial(i) for i in range(n + 1)]

    def ways(ro: int, re: int, parity: str) -> int:
        if parity == 'odd':
            ok = (ro == re) or (ro == re + 1)
        else:
            ok = (re == ro) or (re == ro + 1)
        return fact[ro] * fact[re] if ok else 0

    odds = [x for x in range(1, n + 1) if x % 2 == 1]
    evens = [x for x in range(1, n + 1) if x % 2 == 0]
    ro, re = len(odds), len(evens)

    total = ways(ro, re, 'odd') + ways(ro, re, 'even')
    if k > total:
        return []

    result: List[int] = []
    last_parity = None
    remaining_odds = odds[:]
    remaining_evens = evens[:]

    for _ in range(n):
        candidates = []
        if last_parity != 'odd':
            candidates.extend(('odd', v) for v in remaining_odds)
        if last_parity != 'even':
            candidates.extend(('even', v) for v in remaining_evens)
        candidates.sort(key=lambda t: t[1])

        chosen = None
        for parity, val in candidates:
            if parity == 'odd':
                nro, nre = ro - 1, re
            else:
                nro, nre = ro, re - 1
            next_needed = 'even' if parity == 'odd' else 'odd'
            cnt = ways(nro, nre, next_needed)
            if k <= cnt:
                chosen = (parity, val)
                break
            k -= cnt

        parity, val = chosen
        result.append(val)
        if parity == 'odd':
            remaining_odds.remove(val)
            ro -= 1
        else:
            remaining_evens.remove(val)
            re -= 1
        last_parity = parity

    return result


if __name__ == "__main__":
    print(kthAlternatingPermutation(4, 6))   # [3, 4, 1, 2]
    print(kthAlternatingPermutation(3, 2))   # [3, 2, 1]
    print(kthAlternatingPermutation(2, 3))   # []

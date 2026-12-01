def kthAlternatingPermutation(n, k):
    from functools import lru_cache

    odds = [i for i in range(1, n + 1) if i % 2 == 1]
    evens = [i for i in range(1, n + 1) if i % 2 == 0]
    CAP = 10**18

    @lru_cache(None)
    def count(o, e, last):
        if o + e == 0:
            return 1

        total = 0

        if last != 1 and o > 0:
            total += o * count(o - 1, e, 1)

        if last != 0 and e > 0:
            total += e * count(o, e - 1, 0)

        return min(total, CAP)

    if count(len(odds), len(evens), -1) < k:
        return []

    result = []
    last = -1
    o_count = len(odds)
    e_count = len(evens)

    for _ in range(n):
        candidates = []

        if last != 1:
            for x in odds:
                candidates.append((x, 1))

        if last != 0:
            for x in evens:
                candidates.append((x, 0))

        candidates.sort()

        for num, parity in candidates:
            if parity == 1:
                odds.remove(num)
                ways = count(o_count - 1, e_count, 1)

                if k > ways:
                    k -= ways
                    odds.append(num)
                    odds.sort()
                else:
                    result.append(num)
                    o_count -= 1
                    last = 1
                    break
            else:
                evens.remove(num)
                ways = count(o_count, e_count - 1, 0)

                if k > ways:
                    k -= ways
                    evens.append(num)
                    evens.sort()
                else:
                    result.append(num)
                    e_count -= 1
                    last = 0
                    break

    return result
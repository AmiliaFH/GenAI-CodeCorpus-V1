def main(n, k):
    from functools import lru_cache

    LIMIT = 10**15 + 1

    odds = [i for i in range(1, n + 1) if i % 2 == 1]
    evens = [i for i in range(1, n + 1) if i % 2 == 0]

    @lru_cache(None)
    def count_ways(o, e, prev):
        if o + e == 0:
            return 1

        total = 0

        if prev != 1 and o > 0:
            total += count_ways(o - 1, e, 1)

        if prev != 0 and e > 0:
            total += count_ways(o, e - 1, 0)

        return min(total, LIMIT)

    total = count_ways(len(odds), len(evens), -1)
    if k > total:
        return []

    result = []
    o_left = odds[:]
    e_left = evens[:]
    prev = -1

    while o_left or e_left:
        candidates = sorted(o_left + e_left)

        for num in candidates:
            parity = num % 2

            if parity == prev:
                continue

            if parity == 1:
                cnt = count_ways(len(o_left) - 1, len(e_left), 1)
            else:
                cnt = count_ways(len(o_left), len(e_left) - 1, 0)

            if k > cnt:
                k -= cnt
            else:
                result.append(num)
                if parity == 1:
                    o_left.remove(num)
                else:
                    e_left.remove(num)
                prev = parity
                break
        else:
            return []

    return result
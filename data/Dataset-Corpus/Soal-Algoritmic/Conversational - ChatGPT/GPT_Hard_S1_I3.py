def kthAlternatingPermutation(n: int, k: int):
    LIMIT = 10**15 + 5

    fact = [1] * (n + 1)
    for i in range(1, n + 1):
        fact[i] = min(LIMIT, fact[i - 1] * i)

    def pattern_count(odds, evens, last):
        length = odds + evens
        if length == 0:
            return 1

        start = 1 - last
        if start == 1:
            need_odds = (length + 1) // 2
        else:
            need_odds = length // 2

        need_evens = length - need_odds
        return 1 if need_odds == odds and need_evens == evens else 0

    odds = [i for i in range(1, n + 1) if i % 2 == 1]
    evens = [i for i in range(1, n + 1) if i % 2 == 0]

    if abs(len(odds) - len(evens)) > 1:
        return []

    result = []
    last = -1

    while odds or evens:
        candidates = sorted(odds + evens)

        chosen = None
        for x in candidates:
            if x % 2 == 1:
                no, ne = len(odds) - 1, len(evens)
                if no < 0:
                    continue
                comp = pattern_count(no, ne, 1) * fact[no] * fact[ne]
            else:
                no, ne = len(odds), len(evens) - 1
                if ne < 0:
                    continue
                comp = pattern_count(no, ne, 0) * fact[no] * fact[ne]

            if k > comp:
                k -= comp
            else:
                chosen = x
                break

        if chosen is None:
            return []

        result.append(chosen)
        if chosen % 2 == 1:
            odds.remove(chosen)
            last = 1
        else:
            evens.remove(chosen)
            last = 0

    return result
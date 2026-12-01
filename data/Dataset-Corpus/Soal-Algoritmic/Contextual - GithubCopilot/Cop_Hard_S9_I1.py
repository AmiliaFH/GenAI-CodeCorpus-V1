from collections import Counter, defaultdict


def solution(nums):
    freq = Counter(nums)
    groups = defaultdict(list)
    cache = {}

    def reachable(value):
        if value in cache:
            return cache[value]
        s = list(str(value))
        n = len(s)
        result = {value}
        for i in range(n - 1):
            for j in range(i + 1, n):
                s[i], s[j] = s[j], s[i]
                result.add(int("".join(s)))
                for k in range(n - 1):
                    for l in range(k + 1, n):
                        s[k], s[l] = s[l], s[k]
                        result.add(int("".join(s)))
                        s[k], s[l] = s[l], s[k]
                s[i], s[j] = s[j], s[i]
        cache[value] = result
        return result

    for value in freq:
        key = tuple(sorted(ch for ch in str(value) if ch != "0"))
        groups[key].append(value)

    total = 0
    for values in groups.values():
        values.sort()
        rcache = {value: reachable(value) for value in values}
        for i, u in enumerate(values):
            cu = freq[u]
            total += cu * (cu - 1) // 2
            ru = rcache[u]
            for v in values[i + 1 :]:
                if v in ru or u in rcache[v]:
                    total += cu * freq[v]
    return total

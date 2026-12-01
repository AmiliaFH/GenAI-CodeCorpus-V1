from collections import Counter

def maxDifference(s: str) -> int:
    freq = Counter(s)

    max_odd = max(v for v in freq.values() if v % 2 == 1)
    min_even = min(v for v in freq.values() if v % 2 == 0)

    return max_odd - min_even
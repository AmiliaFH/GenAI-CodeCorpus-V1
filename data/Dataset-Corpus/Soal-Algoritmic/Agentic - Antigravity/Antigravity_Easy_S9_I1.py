from collections import Counter


def max_freq_difference(s: str) -> int:
    freq = Counter(s)
    max_odd = max((f for f in freq.values() if f % 2 == 1), default=None)
    min_even = min((f for f in freq.values() if f % 2 == 0), default=None)
    return max_odd - min_even

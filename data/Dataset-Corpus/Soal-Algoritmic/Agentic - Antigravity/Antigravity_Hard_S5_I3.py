from typing import List


def maxSubarrays(n: int, conflictingPairs: List[List[int]]) -> int:
    bound1 = [0] * (n + 1)
    bound2 = [0] * (n + 1)
    source1 = [-1] * (n + 1)

    pairs_by_hi: List[List[tuple]] = [[] for _ in range(n + 1)]
    for idx, (a, b) in enumerate(conflictingPairs):
        lo, hi = (a, b) if a < b else (b, a)
        pairs_by_hi[hi].append((lo, idx))

    for r in range(1, n + 1):
        b1, b2, s1 = bound1[r - 1], bound2[r - 1], source1[r - 1]
        for lo, idx in pairs_by_hi[r]:
            if lo > b1:
                b2 = b1
                b1 = lo
                s1 = idx
            elif lo > b2:
                b2 = lo
        bound1[r], bound2[r], source1[r] = b1, b2, s1

    base = 0
    gain = [0] * len(conflictingPairs)
    for r in range(1, n + 1):
        base += r - bound1[r]
        if source1[r] != -1:
            gain[source1[r]] += bound1[r] - bound2[r]

    return base + (max(gain) if gain else 0)


if __name__ == "__main__":
    print(maxSubarrays(4, [[2, 3], [1, 4]]))
    print(maxSubarrays(5, [[1, 2], [2, 5], [3, 5]]))

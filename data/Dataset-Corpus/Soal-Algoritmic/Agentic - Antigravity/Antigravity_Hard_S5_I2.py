from typing import List


def maxSubarrays(n: int, conflictingPairs: List[List[int]]) -> int:
    groups: List[List[tuple]] = [[] for _ in range(n + 1)]
    for idx, (a, b) in enumerate(conflictingPairs):
        lo, hi = (a, b) if a < b else (b, a)
        groups[hi].append((lo, idx))

    top1_val = 0
    top1_owner = -1
    top2_val = 0
    base_total = 0
    gain = {}

    for r in range(1, n + 1):
        for lo, idx in groups[r]:
            if lo > top1_val:
                top2_val = top1_val
                top1_val = lo
                top1_owner = idx
            elif lo == top1_val:
                top1_owner = -1
            elif lo > top2_val:
                top2_val = lo

        base_total += r - top1_val

        if top1_owner != -1:
            g = top1_val - top2_val
            gain[top1_owner] = gain.get(top1_owner, 0) + g

    best_gain = max(gain.values()) if gain else 0
    return base_total + best_gain


if __name__ == "__main__":
    print(maxSubarrays(4, [[2, 3], [1, 4]]))  # Expected: 9
    print(maxSubarrays(5, [[1, 2], [2, 5], [3, 5]]))  # Expected: 12

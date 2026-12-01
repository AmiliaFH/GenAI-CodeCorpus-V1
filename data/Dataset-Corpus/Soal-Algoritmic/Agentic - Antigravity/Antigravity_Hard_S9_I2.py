from collections import defaultdict
from typing import List


def countAlmostEqualPairsII(nums: List[int]) -> int:
    def almost_equal(a: str, b: str) -> bool:
        diffs = [i for i in range(len(a)) if a[i] != b[i]]
        k = len(diffs)

        if k == 0 or k in (2, 3):
            return True

        if k == 4:
            i, j, l, m = diffs

            def ok(p: int, q: int) -> bool:
                return a[p] == b[q] and a[q] == b[p]

            return (
                (ok(i, j) and ok(l, m))
                or (ok(i, l) and ok(j, m))
                or (ok(i, m) and ok(j, l))
            )

        return False

    length = max(len(str(x)) for x in nums)
    padded = [str(x).zfill(length) for x in nums]

    groups = defaultdict(list)
    for s in padded:
        groups[''.join(sorted(s))].append(s)

    count = 0
    for group in groups.values():
        size = len(group)
        for i in range(size):
            for j in range(i + 1, size):
                if almost_equal(group[i], group[j]):
                    count += 1

    return count

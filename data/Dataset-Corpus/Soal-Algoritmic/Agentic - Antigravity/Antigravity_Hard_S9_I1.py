from typing import List


def _is_almost_equal(a: str, b: str) -> bool:
    if sorted(a) != sorted(b):
        return False

    diff = [i for i in range(len(a)) if a[i] != b[i]]
    k = len(diff)

    if k == 0 or k == 2 or k == 3:
        return True

    if k == 4:
        i, j, p, q = diff
        pairings = (((i, j), (p, q)), ((i, p), (j, q)), ((i, q), (j, p)))
        for (x, y), (u, v) in pairings:
            if a[x] == b[y] and a[y] == b[x] and a[u] == b[v] and a[v] == b[u]:
                return True
        return False

    return False


def numberOfPairs(nums: List[int]) -> int:
    max_len = max(len(str(num)) for num in nums)
    padded = [str(num).zfill(max_len) for num in nums]

    n = len(padded)
    count = 0
    for i in range(n):
        si = padded[i]
        for j in range(i + 1, n):
            if _is_almost_equal(si, padded[j]):
                count += 1

    return count


if __name__ == "__main__":
    print(numberOfPairs([1023, 2310, 2130, 213]))  # Output: 4
    print(numberOfPairs([1, 10, 100]))              # Output: 3

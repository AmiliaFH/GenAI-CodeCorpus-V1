from bisect import bisect_left
from collections import defaultdict
from typing import List


def find_valid_sequence(word1: str, word2: str) -> List[int]:
    n1, n2 = len(word1), len(word2)

    # suf[i] = smallest p such that word2[p:] is a subsequence of word1[i:]
    suf = [n2] * (n1 + 1)
    p = n2
    for i in range(n1 - 1, -1, -1):
        if p > 0 and word1[i] == word2[p - 1]:
            p -= 1
        suf[i] = p

    positions = defaultdict(list)
    for idx, ch in enumerate(word1):
        positions[ch].append(idx)

    result = []
    i = 0
    used_mismatch = False

    for k in range(n2):
        c = word2[k]
        lst = positions.get(c)
        idx_exact = n1
        if lst:
            pos = bisect_left(lst, i)
            if pos < len(lst):
                idx_exact = lst[pos]

        idx_mismatch = n1
        if not used_mismatch and i < n1 and suf[i + 1] <= k + 1:
            idx_mismatch = i

        if idx_exact <= idx_mismatch:
            chosen, is_mismatch = idx_exact, False
        else:
            chosen, is_mismatch = idx_mismatch, True

        if chosen >= n1:
            return []

        result.append(chosen)
        i = chosen + 1
        if is_mismatch:
            used_mismatch = True

    return result


if __name__ == "__main__":
    print(find_valid_sequence("vbcca", "abc"))   # [0, 1, 2]
    print(find_valid_sequence("bacdc", "abc"))   # [1, 2, 4]
    print(find_valid_sequence("aaaaaa", "aaabc"))  # []
    print(find_valid_sequence("abc", "ab"))      # [0, 1]

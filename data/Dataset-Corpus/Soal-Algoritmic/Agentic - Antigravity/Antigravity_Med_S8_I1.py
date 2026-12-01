from typing import List


def find_valid_sequence(word1: str, word2: str) -> List[int]:
    n, m = len(word1), len(word2)

    # suf[i] = max length of a suffix of word2 that can be matched exactly
    # as a subsequence within word1[i:]
    suf = [0] * (n + 1)
    j = m - 1
    for i in range(n - 1, -1, -1):
        if j >= 0 and word1[i] == word2[j]:
            j -= 1
        suf[i] = m - 1 - j

    result = []
    k = 0
    used_swap = False

    for i in range(n):
        if k == m:
            break
        if word1[i] == word2[k]:
            result.append(i)
            k += 1
        elif not used_swap and suf[i + 1] >= m - k - 1:
            result.append(i)
            k += 1
            used_swap = True

    return result if k == m else []

def findValidSequence(word1: str, word2: str) -> list[int]:
    n, m = len(word1), len(word2)

    # suf[i] = length of the longest suffix of word2 that is an exact
    # subsequence of word1[i:]
    suf = [0] * (n + 1)
    j = m - 1
    for i in range(n - 1, -1, -1):
        if j >= 0 and word1[i] == word2[j]:
            j -= 1
        suf[i] = m - 1 - j

    result = []
    i = k = 0
    used_change = False

    while i < n and k < m:
        if word1[i] == word2[k]:
            result.append(i)
            i += 1
            k += 1
        elif not used_change and suf[i + 1] >= m - k - 1:
            result.append(i)
            used_change = True
            i += 1
            k += 1
        else:
            i += 1

    return result if k == m else []

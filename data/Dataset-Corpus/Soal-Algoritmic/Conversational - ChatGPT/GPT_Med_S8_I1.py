def validSequence(word1, word2):
    n1, n2 = len(word1), len(word2)

    suf = [0] * (n1 + 1)
    suf[n1] = n2
    j = n2 - 1

    for i in range(n1 - 1, -1, -1):
        if j >= 0 and word1[i] == word2[j]:
            j -= 1
        suf[i] = j + 1

    res = []
    j = 0
    used = False

    for i in range(n1):
        if j >= n2:
            break

        if word1[i] == word2[j]:
            res.append(i)
            j += 1
        elif not used and suf[i + 1] <= j + 1:
            used = True
            res.append(i)
            j += 1

    return res if len(res) == n2 else []
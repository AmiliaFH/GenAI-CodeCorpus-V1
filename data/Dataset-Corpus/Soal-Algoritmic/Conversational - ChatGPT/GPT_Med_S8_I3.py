def main(word1: str, word2: str):
    from bisect import bisect_left, bisect_right

    n = len(word1)
    m = len(word2)

    pos = [[] for _ in range(26)]
    for i, c in enumerate(word1):
        pos[ord(c) - 97].append(i)

    def latest_before(char_idx, limit):
        arr = pos[char_idx]
        k = bisect_left(arr, limit)
        return arr[k - 1] if k > 0 else -1

    def earliest_after(char_idx, start, limit):
        arr = pos[char_idx]
        k = bisect_right(arr, start)
        if k < len(arr) and arr[k] < limit:
            return arr[k]
        return -1

    def earliest_non_char_after(char_idx, start, limit):
        ans = limit
        for c in range(26):
            if c != char_idx:
                arr = pos[c]
                k = bisect_right(arr, start)
                if k < len(arr) and arr[k] < ans:
                    ans = arr[k]
        return ans if ans < limit else -1

    exact = [-1] * (m + 1)
    almost = [-1] * (m + 1)
    exact[m] = n
    almost[m] = n

    for i in range(m - 1, -1, -1):
        c = ord(word2[i]) - 97

        if exact[i + 1] != -1:
            exact[i] = latest_before(c, exact[i + 1])

        best = -1
        if almost[i + 1] != -1:
            best = max(best, latest_before(c, almost[i + 1]))

        if exact[i + 1] != -1:
            for ch in range(26):
                if ch != c:
                    p = latest_before(ch, exact[i + 1])
                    if p > best:
                        best = p

        almost[i] = best

    if almost[0] == -1:
        return []

    ans = []
    prev = -1
    used = False

    for i in range(m):
        c = ord(word2[i]) - 97
        chosen = -1

        if used:
            if exact[i + 1] != -1:
                chosen = earliest_after(c, prev, exact[i + 1])
        else:
            if almost[i + 1] != -1:
                chosen = earliest_after(c, prev, almost[i + 1])

            if chosen == -1 and exact[i + 1] != -1:
                chosen = earliest_non_char_after(c, prev, exact[i + 1])
                if chosen != -1:
                    used = True

        if chosen == -1:
            return []

        if word1[chosen] != word2[i]:
            used = True

        ans.append(chosen)
        prev = chosen

    return ans
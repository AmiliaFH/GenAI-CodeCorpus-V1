import bisect


def solve(word1, word2):
    n, m = len(word1), len(word2)
    buckets = [[] for _ in range(26)]
    for i, ch in enumerate(word1):
        buckets[ord(ch) - 97].append(i)

    pref = [-1] * (m + 1)
    cur = -1
    for j, ch in enumerate(word2):
        lst = buckets[ord(ch) - 97]
        if not lst:
            pref[j + 1] = n
            cur = n
            break
        k = bisect.bisect_right(lst, cur)
        if k == len(lst):
            pref[j + 1] = n
            cur = n
            break
        cur = lst[k]
        pref[j + 1] = cur
    else:
        pass

    max_start = [-1] * (m + 1)
    max_start[m] = n
    cur = n
    for j in range(m - 1, -1, -1):
        lst = buckets[ord(word2[j]) - 97]
        k = bisect.bisect_left(lst, cur) - 1
        if k < 0:
            max_start[j] = -1
            cur = -1
        else:
            cur = lst[k]
            max_start[j] = cur

    exact = None
    if pref[m] < n:
        exact = pref[1:]

    for t in range(m):
        prev = pref[t]
        if prev == n:
            break
        i = prev + 1
        if i >= n:
            break
        if t + 1 < m and (max_start[t + 1] < 0 or i + 1 > max_start[t + 1]):
            continue
        if exact is not None and i == pref[t + 1]:
            return exact
        if exact is None or i < pref[t + 1]:
            ans = [0] * m
            for j in range(t):
                ans[j] = pref[j + 1]
            ans[t] = i
            cur = i
            for j in range(t + 1, m):
                lst = buckets[ord(word2[j]) - 97]
                k = bisect.bisect_right(lst, cur)
                if k == len(lst):
                    return []
                cur = lst[k]
                ans[j] = cur
            return ans

    return exact or []

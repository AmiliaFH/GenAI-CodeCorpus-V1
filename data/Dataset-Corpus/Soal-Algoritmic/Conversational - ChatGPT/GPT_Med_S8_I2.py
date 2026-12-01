def validSequence(word1: str, word2: str):
    from bisect import bisect_left

    n, m = len(word1), len(word2)

    positions = [[] for _ in range(26)]
    for i, ch in enumerate(word1):
        positions[ord(ch) - 97].append(i)

    size = 1
    while size < n:
        size <<= 1
    seg = [0] * (2 * size)

    for i, ch in enumerate(word1):
        seg[size + i] = 1 << (ord(ch) - 97)

    for i in range(size - 1, 0, -1):
        seg[i] = seg[2 * i] | seg[2 * i + 1]

    def first_diff(node, left, right, ql, qr, c):
        if right < ql or left > qr:
            return -1
        if ql <= left and right <= qr:
            if seg[node] == (1 << c):
                return -1
            if left == right:
                return left
        mid = (left + right) // 2
        res = first_diff(node * 2, left, mid, ql, qr, c)
        if res != -1:
            return res
        return first_diff(node * 2 + 1, mid + 1, right, ql, qr, c)

    exact = [n] * (m + 1)
    for j in range(m - 1, -1, -1):
        c = ord(word2[j]) - 97
        limit = exact[j + 1]
        idx = bisect_left(positions[c], 0)
        if idx < len(positions[c]) and positions[c][idx] < limit:
            exact[j] = positions[c][idx]

    almost = [n] * (m + 1)
    for j in range(m - 1, -1, -1):
        c = ord(word2[j]) - 97

        limit_match = almost[j + 1]
        idx = bisect_left(positions[c], 0)
        match_pos = n
        if idx < len(positions[c]) and positions[c][idx] < limit_match:
            match_pos = positions[c][idx]

        limit_diff = exact[j + 1]
        diff_pos = n
        if limit_diff > 0:
            diff_pos = first_diff(1, 0, size - 1, 0, limit_diff - 1, c)

        almost[j] = min(match_pos, diff_pos)

    ans = []
    prev = 0
    for j in range(m):
        c = ord(word2[j]) - 97

        match_pos = n
        idx = bisect_left(positions[c], prev)
        if idx < len(positions[c]):
            p = positions[c][idx]
            if p < almost[j + 1]:
                match_pos = p

        diff_pos = n
        if exact[j + 1] > prev:
            diff_pos = first_diff(1, 0, size - 1, prev, exact[j + 1] - 1, c)

        choose = min(match_pos, diff_pos)
        if choose == n:
            return []

        ans.append(choose)
        prev = choose + 1

    return ans
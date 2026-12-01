from bisect import bisect_left, bisect_right

def solve(word1: str, word2: str) -> list[int]:
    n = len(word1)
    m = len(word2)
    pos_lists = [[] for _ in range(26)]
    for i, ch in enumerate(word1):
        pos_lists[ord(ch) - 97].append(i)

    r = [-1] * (m + 1)
    r[m] = n
    curr = n
    for j in range(m - 1, -1, -1):
        lst = pos_lists[ord(word2[j]) - 97]
        idx = bisect_left(lst, curr) - 1
        if idx < 0:
            break
        curr = lst[idx]
        r[j] = curr

    R1 = [-1] * (m + 1)
    R1[m] = n
    for j in range(m - 1, -1, -1):
        opt_mismatch = -1
        if j == m - 1:
            opt_mismatch = n - 1
        elif r[j + 1] != -1:
            opt_mismatch = r[j + 1] - 1
        opt_exact = -1
        if R1[j + 1] != -1:
            lst = pos_lists[ord(word2[j]) - 97]
            if lst:
                limit = R1[j + 1] - 1
                if limit >= 0:
                    idx = bisect_right(lst, limit) - 1
                    if idx >= 0:
                        opt_exact = lst[idx]
        if opt_mismatch == -1 and opt_exact == -1:
            R1[j] = -1
        else:
            R1[j] = opt_mismatch if opt_mismatch > opt_exact else opt_exact

    seq: list[int] = []
    prev = -1
    rem = 1
    for j in range(m):
        ch = word2[j]
        lst = pos_lists[ord(ch) - 97]
        exact_idx = None
        if lst:
            idx = bisect_left(lst, prev + 1)
            if idx < len(lst):
                exact_idx = lst[idx]

        exact_feasible = False
        if exact_idx is not None:
            if rem == 1:
                exact_feasible = exact_idx + 1 <= R1[j + 1]
            else:
                exact_feasible = (j + 1 == m) or (r[j + 1] != -1 and exact_idx + 1 <= r[j + 1])

        mismatch_idx = None
        if rem == 1:
            if j == m - 1:
                if prev + 1 < n:
                    mismatch_idx = prev + 1
            elif r[j + 1] != -1 and prev + 2 <= r[j + 1]:
                mismatch_idx = prev + 1

        if exact_feasible and (mismatch_idx is None or exact_idx <= mismatch_idx):
            seq.append(exact_idx)
            prev = exact_idx
        elif mismatch_idx is not None:
            seq.append(mismatch_idx)
            prev = mismatch_idx
            rem = 0
        else:
            return []

    return seq

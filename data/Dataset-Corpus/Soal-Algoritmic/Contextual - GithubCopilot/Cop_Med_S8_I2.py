from bisect import bisect_left, bisect_right

def main(word1, word2):
    n = len(word1)
    m = len(word2)
    positions = [[] for _ in range(26)]
    for i, ch in enumerate(word1):
        positions[ord(ch) - 97].append(i)

    pre_end = [-1] * (m + 1)
    prefix_indices = [0] * m
    current = -1
    for k in range(m):
        char_list = positions[ord(word2[k]) - 97]
        idx = bisect_right(char_list, current)
        if idx == len(char_list):
            pre_end[k + 1] = n
            break
        current = char_list[idx]
        prefix_indices[k] = current
        pre_end[k + 1] = current

    suf_end = [0] * (m + 1)
    suf_end[m] = n
    current = n
    for k in range(m - 1, -1, -1):
        char_list = positions[ord(word2[k]) - 97]
        idx = bisect_left(char_list, current) - 1
        if idx < 0:
            suf_end[k] = -1
            break
        current = char_list[idx]
        suf_end[k] = current

    best_t = -1
    for t in range(m):
        if pre_end[t] < n and pre_end[t] + 1 < suf_end[t + 1]:
            best_t = t
            break

    if best_t == -1:
        return []

    result = []
    if best_t > 0:
        result.extend(prefix_indices[:best_t])
    mismatch_index = pre_end[best_t] + 1
    result.append(mismatch_index)

    current = mismatch_index
    for k in range(best_t + 1, m):
        char_list = positions[ord(word2[k]) - 97]
        idx = bisect_right(char_list, current)
        if idx == len(char_list):
            return []
        current = char_list[idx]
        result.append(current)

    return result

def solution(nums, queries):
    import bisect
    maxv = max(nums)
    freq = [0] * (maxv + 1)
    for x in nums:
        freq[x] += 1
    cnt = [0] * (maxv + 1)
    for d in range(1, maxv + 1):
        total = 0
        for m in range(d, maxv + 1, d):
            total += freq[m]
        cnt[d] = total
    pair_count = [0] * (maxv + 1)
    for d in range(1, maxv + 1):
        c = cnt[d]
        pair_count[d] = c * (c - 1) // 2
    exact = [0] * (maxv + 1)
    for d in range(maxv, 0, -1):
        total = pair_count[d]
        for m in range(d + d, maxv + 1, d):
            total -= exact[m]
        exact[d] = total
    values = []
    cum = []
    running = 0
    for d in range(1, maxv + 1):
        if exact[d]:
            running += exact[d]
            values.append(d)
            cum.append(running)
    answer = []
    for q in queries:
        idx = bisect.bisect_right(cum, q)
        answer.append(values[idx])
    return answer

from bisect import bisect_right


def solution(nums, queries):
    maxv = max(nums)
    freq = [0] * (maxv + 1)
    for x in nums:
        freq[x] += 1

    multiples = [0] * (maxv + 1)
    for x in range(1, maxv + 1):
        count = 0
        for y in range(x, maxv + 1, x):
            count += freq[y]
        multiples[x] = count

    exact = [0] * (maxv + 1)
    for x in range(maxv, 0, -1):
        c = multiples[x]
        if c < 2:
            continue
        total = c * (c - 1) // 2
        for y in range(x + x, maxv + 1, x):
            total -= exact[y]
        exact[x] = total

    cumulative = []
    values = []
    running = 0
    for x in range(1, maxv + 1):
        count = exact[x]
        if count:
            running += count
            cumulative.append(running)
            values.append(x)

    answer = []
    for q in queries:
        idx = bisect_right(cumulative, q)
        answer.append(values[idx])
    return answer

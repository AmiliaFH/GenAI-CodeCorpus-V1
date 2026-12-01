from collections import deque

def solve(eventTime, k, startTime, endTime):
    n = len(startTime)
    gaps = [startTime[0]]
    for i in range(1, n):
        gaps.append(startTime[i] - endTime[i - 1])
    gaps.append(eventTime - endTime[-1])

    ans = max(gaps)

    dq = deque()
    for idx in range(1, min(n, k) + 1):
        while dq and gaps[dq[-1]] <= gaps[idx]:
            dq.pop()
        dq.append(idx)

    for left in range(n):
        if dq:
            ans = max(ans, gaps[left] + gaps[dq[0]])

        remove_idx = left + 1
        if dq and dq[0] == remove_idx:
            dq.popleft()

        add_idx = left + k + 1
        if add_idx <= n:
            while dq and gaps[dq[-1]] <= gaps[add_idx]:
                dq.pop()
            dq.append(add_idx)

    return ans
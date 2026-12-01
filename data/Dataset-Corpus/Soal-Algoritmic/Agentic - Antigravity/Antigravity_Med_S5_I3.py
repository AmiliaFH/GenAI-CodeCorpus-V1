from typing import List


def maxFreeTime(eventTime: int, k: int, startTime: List[int], endTime: List[int]) -> int:
    n = len(startTime)

    gaps = [startTime[0]]
    for i in range(1, n):
        gaps.append(startTime[i] - endTime[i - 1])
    gaps.append(eventTime - endTime[-1])

    window = min(k, n)
    size = window + 1

    current = sum(gaps[:size])
    best = current

    for i in range(size, len(gaps)):
        current += gaps[i] - gaps[i - size]
        if current > best:
            best = current

    return best

def main(eventTime: int, k: int, startTime: list[int], endTime: list[int]) -> int:
    n = len(startTime)

    gaps = [startTime[0]]
    for i in range(1, n):
        gaps.append(startTime[i] - endTime[i - 1])
    gaps.append(eventTime - endTime[-1])

    gaps.sort(reverse=True)
    return sum(gaps[: min(k + 1, len(gaps))])
def main(eventTime, k, startTime, endTime):
    n = len(startTime)
    gaps = [startTime[0]]
    for i in range(1, n):
        gaps.append(startTime[i] - endTime[i - 1])
    gaps.append(eventTime - endTime[-1])

    durations = [endTime[i] - startTime[i] for i in range(n)]
    durations.sort(reverse=True)

    moved_total = 0
    for i in range(min(k, len(durations))):
        moved_total += durations[i]

    total_gaps = sum(gaps)
    answer = 0
    for gap in gaps:
        answer = max(answer, gap + min(moved_total, total_gaps - gap))

    return answer

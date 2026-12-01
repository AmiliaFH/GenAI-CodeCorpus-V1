def solve(n, rectangles):
    def can_split(intervals):
        intervals.sort()
        current_max = intervals[0][1]
        splits = 0
        for i in range(len(intervals) - 1):
            current_max = max(current_max, intervals[i][1])
            if current_max <= intervals[i + 1][0]:
                splits += 1
                if splits >= 2:
                    return True
        return False

    if not rectangles:
        return False

    y_intervals = [(y1, y2) for _, y1, _, y2 in rectangles]
    x_intervals = [(x1, x2) for x1, _, x2, _ in rectangles]

    return can_split(y_intervals) or can_split(x_intervals)

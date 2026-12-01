def checkValidCuts(n, rectangles):
    def can_split(intervals):
        intervals.sort()
        merged = 0
        cur_end = -1
        for s, e in intervals:
            if s < cur_end:
                cur_end = max(cur_end, e)
            else:
                merged += 1
                cur_end = e
        return merged >= 3

    x_intervals = [(r[0], r[2]) for r in rectangles]
    y_intervals = [(r[1], r[3]) for r in rectangles]

    return can_split(x_intervals) or can_split(y_intervals)
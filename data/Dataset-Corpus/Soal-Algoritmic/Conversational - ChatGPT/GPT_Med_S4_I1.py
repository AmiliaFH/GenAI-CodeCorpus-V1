def checkValidCuts(n, rectangles):
    def can_split(intervals):
        intervals.sort()
        merged = 0
        end = -1
        for s, e in intervals:
            if merged == 0:
                merged = 1
                end = e
            elif s < end:
                if e > end:
                    end = e
            else:
                merged += 1
                end = e
                if merged >= 3:
                    return True
        return False

    x_intervals = [(r[0], r[2]) for r in rectangles]
    if can_split(x_intervals):
        return True

    y_intervals = [(r[1], r[3]) for r in rectangles]
    return can_split(y_intervals)
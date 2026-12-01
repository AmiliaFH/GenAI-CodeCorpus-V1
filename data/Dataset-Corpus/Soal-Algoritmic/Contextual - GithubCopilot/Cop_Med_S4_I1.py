def main(n, rectangles):
    def can_cut(intervals):
        intervals.sort(key=lambda x: x[0])
        valid_boundaries = 0
        max_end = intervals[0][1]

        for i in range(len(intervals) - 1):
            max_end = max(max_end, intervals[i][1])
            if max_end <= intervals[i + 1][0]:
                valid_boundaries += 1
                if valid_boundaries >= 2:
                    return True

        return False

    horizontal_intervals = [(y1, y2) for _, y1, _, y2 in rectangles]
    vertical_intervals = [(x1, x2) for x1, _, x2, _ in rectangles]

    return can_cut(horizontal_intervals) or can_cut(vertical_intervals)

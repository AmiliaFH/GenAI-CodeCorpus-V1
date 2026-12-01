def check_valid_cuts(n: int, rectangles: list[list[int]]) -> bool:
    def has_three_sections(intervals: list[tuple[int, int]]) -> bool:
        intervals.sort()
        groups = 0
        max_end = -1
        for start, end in intervals:
            if start >= max_end:
                groups += 1
                if groups >= 3:
                    return True
            max_end = max(max_end, end)
        return False

    x_intervals = [(r[0], r[2]) for r in rectangles]
    y_intervals = [(r[1], r[3]) for r in rectangles]

    return has_three_sections(x_intervals) or has_three_sections(y_intervals)

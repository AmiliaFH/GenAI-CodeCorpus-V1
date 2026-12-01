from typing import List


def checkValidCuts(n: int, rectangles: List[List[int]]) -> bool:
    def has_three_sections(intervals: List[List[int]]) -> bool:
        intervals.sort(key=lambda iv: iv[0])
        sections = 0
        max_end = intervals[0][1]
        for start, end in intervals[1:]:
            if start >= max_end:
                sections += 1
                max_end = end
            else:
                max_end = max(max_end, end)
        return sections >= 2

    x_intervals = [[r[0], r[2]] for r in rectangles]
    y_intervals = [[r[1], r[3]] for r in rectangles]

    return has_three_sections(x_intervals) or has_three_sections(y_intervals)

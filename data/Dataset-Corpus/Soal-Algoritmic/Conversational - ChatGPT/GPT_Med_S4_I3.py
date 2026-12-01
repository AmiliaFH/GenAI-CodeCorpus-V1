from typing import List

def checkValidCuts(n: int, rectangles: List[List[int]]) -> bool:
    def can_split(intervals: List[List[int]]) -> bool:
        intervals.sort()
        merged = 0
        cur_l, cur_r = intervals[0]
        for l, r in intervals[1:]:
            if l < cur_r:
                if r > cur_r:
                    cur_r = r
            else:
                merged += 1
                cur_l, cur_r = l, r
        merged += 1
        return merged >= 3

    x_intervals = [[r[0], r[2]] for r in rectangles]
    y_intervals = [[r[1], r[3]] for r in rectangles]

    return can_split(x_intervals) or can_split(y_intervals)
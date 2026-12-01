def canMakeTwoCuts(n, rectangles):
    def has_valid_split(intervals):
        intervals = sorted(intervals)
        merged_count = 0
        current_end = -1
        for start, end in intervals:
            if start >= current_end:
                merged_count += 1
                current_end = end
            else:
                current_end = max(current_end, end)
        return merged_count >= 3

    horizontal = [(r[1], r[3]) for r in rectangles]
    vertical = [(r[0], r[2]) for r in rectangles]

    return has_valid_split(horizontal) or has_valid_split(vertical)

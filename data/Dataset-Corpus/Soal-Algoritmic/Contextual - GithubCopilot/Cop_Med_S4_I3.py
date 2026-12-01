def solution(n, rectangles):
    def can_partition(intervals, axis_length):
        total = len(intervals)
        if total < 3:
            return False

        intervals_by_start = sorted(intervals, key=lambda x: x[0])
        intervals_by_end = sorted(intervals, key=lambda x: x[1])
        boundaries = sorted({coord for interval in intervals for coord in interval})

        j = 0
        k = 0
        max_end = 0
        valid_low = []
        valid_high = []

        for coord in boundaries:
            while j < total and intervals_by_start[j][0] < coord:
                max_end = max(max_end, intervals_by_start[j][1])
                j += 1
            while k < total and intervals_by_end[k][1] <= coord:
                k += 1

            if 0 < coord < axis_length and max_end <= coord:
                valid_low.append(k)
                valid_high.append(total - j)

        if len(valid_low) < 2:
            return False

        first_nonempty = None
        for idx, count in enumerate(valid_low):
            if count >= 1:
                first_nonempty = idx
                break
        if first_nonempty is None:
            return False

        base_low = valid_low[first_nonempty]
        remaining = total - 1
        for idx in range(first_nonempty + 1, len(valid_low)):
            if valid_high[idx] >= 1 and base_low + valid_high[idx] <= remaining:
                return True

        return False

    if can_partition([(x1, x2) for x1, _, x2, _ in rectangles], n):
        return True
    return can_partition([(y1, y2) for _, y1, _, y2 in rectangles], n)

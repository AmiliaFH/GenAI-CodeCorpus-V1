def max_free_time(event_time: int, k: int, start_time: list[int], end_time: list[int]) -> int:
    n = len(start_time)

    # Build the list of free-time gaps: before first meeting, between
    # consecutive meetings, and after the last meeting.
    gaps = [start_time[0]]
    for i in range(1, n):
        gaps.append(start_time[i] - end_time[i - 1])
    gaps.append(event_time - end_time[-1])

    # Rescheduling at most k meetings lets us merge up to k+1
    # consecutive gaps into one contiguous free block. Find the
    # maximum sum of any window of (k+1) consecutive gaps.
    window_size = min(k + 1, len(gaps))

    current_sum = sum(gaps[:window_size])
    max_free = current_sum

    for i in range(window_size, len(gaps)):
        current_sum += gaps[i] - gaps[i - window_size]
        max_free = max(max_free, current_sum)

    return max_free

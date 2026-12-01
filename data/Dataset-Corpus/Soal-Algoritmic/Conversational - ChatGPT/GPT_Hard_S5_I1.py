def maxSubarrays(n, conflictingPairs):
    import heapq

    m = len(conflictingPairs)
    events = [[] for _ in range(n + 1)]

    for i, (a, b) in enumerate(conflictingPairs):
        l, r = (a, b) if a < b else (b, a)
        events[r].append((l, i))

    heap = []
    gain = [0] * m
    total = 0

    for r in range(1, n + 1):
        for l, idx in events[r]:
            heapq.heappush(heap, (-l, idx))

        if heap:
            max_l, max_id = -heap[0][0], heap[0][1]
            second_l = -heap[1][0] if len(heap) > 1 else 0

            total += r - max_l

            if max_l > second_l:
                gain[max_id] += max_l - second_l
        else:
            total += r

    return total + max(gain)
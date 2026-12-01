def solution(n, conflictingPairs):
    pairs = []
    for a, b in conflictingPairs:
        if a < b:
            pairs.append((a, b))
        else:
            pairs.append((b, a))

    buckets = [[] for _ in range(n + 2)]
    for idx, (a, b) in enumerate(pairs):
        buckets[a].append((b, idx))

    min1_val = n + 1
    min1_count = 0
    min2_val = n + 1
    current_unique = None
    benefit = [0] * len(pairs)
    total = 0

    for l in range(n, 0, -1):
        for b, idx in buckets[l]:
            if b < min1_val:
                min2_val = min1_val
                min1_val = b
                min1_count = 1
                current_unique = idx
            elif b == min1_val:
                min1_count += 1
                current_unique = None
            elif b < min2_val:
                min2_val = b

        if min1_count != 1:
            current_unique = None

        score1 = min1_val - l
        score2 = (min1_val if min1_count >= 2 else min2_val) - l
        if score1 < 0:
            score1 = 0
        if score2 < 0:
            score2 = 0

        total += score1
        if current_unique is not None:
            benefit[current_unique] += score2 - score1

    return total + max(benefit)

def maxSubarraysAfterRemovingConflict(n, conflictingPairs):
    from collections import defaultdict

    conflicts = defaultdict(list)

    for a, b in conflictingPairs:
        if a > b:
            a, b = b, a
        conflicts[b].append(a)

    ans = 0
    extra = [0] * (n + 2)

    max1 = max2 = 0
    count1 = 0
    gain = [0] * (n + 2)

    for r in range(1, n + 1):
        if r in conflicts:
            for l in conflicts[r]:
                if l > max1:
                    max2 = max1
                    max1 = l
                    count1 = 1
                elif l == max1:
                    count1 += 1
                elif l > max2:
                    max2 = l

        ans += r - max1

        if max1:
            if count1 == 1:
                gain[max1] += max1 - max2

    return ans + max(gain)
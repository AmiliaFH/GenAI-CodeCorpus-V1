from math import gcd

def main(nums, queries):
    max_val = max(nums)
    freq = [0] * (max_val + 1)

    for x in nums:
        freq[x] += 1

    gcd_count = [0] * (max_val + 1)

    for g in range(1, max_val + 1):
        multiples = 0
        for x in range(g, max_val + 1, g):
            multiples += freq[x]

        if multiples >= 2:
            pairs = multiples * (multiples - 1) // 2

            for x in range(g, max_val + 1, g):
                if freq[x]:
                    for y in range(x + g, max_val + 1, g):
                        if freq[y]:
                            pairs -= freq[x] * freq[y]

                    if freq[x] >= 2:
                        pairs -= freq[x] * (freq[x] - 1) // 2

            gcd_count[g] = pairs

    # Compute exact counts using descending inclusion-exclusion.
    for g in range(max_val, 0, -1):
        total = 0
        for multiple in range(g * 2, max_val + 1, g):
            total += gcd_count[multiple]
        gcd_count[g] -= total

    prefix = [0] * (max_val + 1)
    running = 0

    for g in range(1, max_val + 1):
        running += gcd_count[g]
        prefix[g] = running

    answer = []

    for q in queries:
        lo, hi = 1, max_val
        while lo < hi:
            mid = (lo + hi) // 2
            if prefix[mid] > q:
                hi = mid
            else:
                lo = mid + 1
        answer.append(lo)

    return answer
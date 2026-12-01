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

        if multiples < 2:
            continue

        total_pairs = multiples * (multiples - 1) // 2

        for x in range(2 * g, max_val + 1, g):
            inner = 0
            for y in range(x, max_val + 1, x):
                inner += freq[y]
            if inner >= 2:
                total_pairs -= inner * (inner - 1) // 2

        gcd_count[g] = total_pairs

    prefix = [0] * (max_val + 1)
    running = 0

    for g in range(1, max_val + 1):
        running += gcd_count[g]
        prefix[g] = running

    answer = []

    for q in queries:
        left, right = 1, max_val
        while left < right:
            mid = (left + right) // 2
            if prefix[mid] > q:
                right = mid
            else:
                left = mid + 1
        answer.append(left)

    return answer
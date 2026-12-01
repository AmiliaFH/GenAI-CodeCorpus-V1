from math import isqrt

def main(nums, queries):
    max_val = max(nums)
    freq = [0] * (max_val + 1)

    for x in nums:
        freq[x] += 1

    exact = [0] * (max_val + 1)

    for d in range(max_val, 0, -1):
        count = 0
        for multiple in range(d, max_val + 1, d):
            count += freq[multiple]

        if count >= 2:
            pairs = count * (count - 1) // 2

            for multiple in range(d * 2, max_val + 1, d):
                pairs -= exact[multiple]

            exact[d] = pairs

    prefix = 0
    answer = []
    sorted_queries = sorted(enumerate(queries), key=lambda x: x[1])
    query_idx = 0

    for gcd_value in range(1, max_val + 1):
        prefix += exact[gcd_value]

        while query_idx < len(sorted_queries) and sorted_queries[query_idx][1] < prefix:
            original_idx, _ = sorted_queries[query_idx]
            answer.append((original_idx, gcd_value))
            query_idx += 1

    result = [0] * len(queries)
    for idx, value in answer:
        result[idx] = value

    return result
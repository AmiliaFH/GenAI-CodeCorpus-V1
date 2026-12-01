def main(nums, k):
    n = len(nums)
    if n < k or k <= 0:
        return -1

    window_freq = {}
    window_count = {}

    for x in nums[:k]:
        window_freq[x] = window_freq.get(x, 0) + 1

    for x in window_freq:
        window_count[x] = window_count.get(x, 0) + 1

    for i in range(k, n):
        out_val = nums[i - k]
        in_val = nums[i]

        window_freq[out_val] -= 1
        if window_freq[out_val] == 0:
            del window_freq[out_val]
            window_count[out_val] -= 1

        if window_freq.get(in_val, 0) == 0:
            window_count[in_val] = window_count.get(in_val, 0) + 1
        window_freq[in_val] = window_freq.get(in_val, 0) + 1

    result = -1
    for x, c in window_count.items():
        if c == 1 and x > result:
            result = x

    return result

def largest_almost_missing(nums, k):
    from collections import defaultdict

    n = len(nums)
    if n == 0 or k <= 0 or k > n:
        return -1

    window_count = defaultdict(int)  # number of subarrays of size k containing the value
    freq = defaultdict(int)          # frequency of each value in current window

    for i in range(n):
        freq[nums[i]] += 1

        if i >= k:
            left_val = nums[i - k]
            freq[left_val] -= 1
            if freq[left_val] == 0:
                del freq[left_val]

        if i >= k - 1:
            for val in freq:
                window_count[val] += 1

    result = -1
    for val, cnt in window_count.items():
        if cnt == 1:
            result = max(result, val)

    return result


if __name__ == "__main__":
    print(largest_almost_missing([3, 9, 2, 1, 7], 3))     # 7
    print(largest_almost_missing([3, 9, 7, 2, 1, 7], 4))  # 3
    print(largest_almost_missing([0, 0], 1))               # -1

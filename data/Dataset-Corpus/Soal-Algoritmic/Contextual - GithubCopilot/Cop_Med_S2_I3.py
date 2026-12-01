def max_subarray_sum_divisible_by_k(nums, k):
    prefix_sum = 0
    best = float("-inf")
    min_prefix = {0: 0}

    for num in nums:
        prefix_sum += num
        rem = prefix_sum % k

        if rem in min_prefix:
            best = max(best, prefix_sum - min_prefix[rem])
            min_prefix[rem] = min(min_prefix[rem], prefix_sum)
        else:
            min_prefix[rem] = prefix_sum

    return best if best != float("-inf") else 0
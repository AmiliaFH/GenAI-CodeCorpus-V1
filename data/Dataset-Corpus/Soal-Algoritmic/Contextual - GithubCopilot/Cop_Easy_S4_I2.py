def solution(nums):
    n = len(nums)
    count = 0

    for start in range(n):
        if nums[start] != 0:
            continue

        for direction in (-1, 1):
            arr = nums[:]
            curr = start
            d = direction

            while 0 <= curr < n:
                if arr[curr] == 0:
                    curr += d
                else:
                    arr[curr] -= 1
                    d = -d
                    curr += d

            if all(x == 0 for x in arr):
                count += 1

    return count

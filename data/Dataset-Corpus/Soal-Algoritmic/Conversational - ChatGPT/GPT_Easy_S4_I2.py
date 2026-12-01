def countValidSelections(nums):
    n = len(nums)
    ans = 0

    for start in range(n):
        if nums[start] != 0:
            continue
        for d in (-1, 1):
            arr = nums[:]
            curr = start
            direction = d

            while 0 <= curr < n:
                if arr[curr] == 0:
                    curr += direction
                else:
                    arr[curr] -= 1
                    direction = -direction
                    curr += direction

            if all(x == 0 for x in arr):
                ans += 1

    return ans
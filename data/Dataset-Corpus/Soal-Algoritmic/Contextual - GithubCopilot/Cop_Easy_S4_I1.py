def solution(nums):
    n = len(nums)
    ans = 0

    for start in range(n):
        if nums[start] != 0:
            continue

        for direction in (-1, 1):
            arr = nums[:]
            curr = start
            move = direction

            while 0 <= curr < n:
                if arr[curr] == 0:
                    curr += move
                else:
                    arr[curr] -= 1
                    move *= -1
                    curr += move

            if all(x == 0 for x in arr):
                ans += 1

    return ans

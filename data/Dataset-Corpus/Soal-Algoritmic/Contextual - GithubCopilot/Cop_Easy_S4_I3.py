def main(nums):
    n = len(nums)
    zeros = [i for i, value in enumerate(nums) if value == 0]
    ans = 0

    for start in zeros:
        for direction in (-1, 1):
            arr = nums[:]
            curr = start
            move = direction
            while 0 <= curr < n:
                if arr[curr] == 0:
                    curr += move
                else:
                    arr[curr] -= 1
                    move = -move
                    curr += move
            if all(value == 0 for value in arr):
                ans += 1

    return ans

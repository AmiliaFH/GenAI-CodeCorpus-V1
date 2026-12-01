def solution(nums):
    return min(sum(int(ch) for ch in str(num)) for num in nums)
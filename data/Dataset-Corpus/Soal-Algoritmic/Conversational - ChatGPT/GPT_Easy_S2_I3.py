def getSneakyNumbers(nums):
    freq = [0] * (len(nums) - 1)
    ans = []
    for x in nums:
        freq[x] += 1
        if freq[x] == 2:
            ans.append(x)
    return ans
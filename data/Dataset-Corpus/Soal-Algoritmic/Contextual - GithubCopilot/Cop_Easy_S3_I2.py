def main(s: str, k: int) -> int:
    n = len(s)
    if k >= n:
        return n * (n + 1) // 2

    left = 0
    zeros = 0
    ones = 0
    ans = 0

    for right, ch in enumerate(s):
        if ch == '0':
            zeros += 1
        else:
            ones += 1

        while zeros > k and ones > k:
            if s[left] == '0':
                zeros -= 1
            else:
                ones -= 1
            left += 1

        ans += right - left + 1

    return ans
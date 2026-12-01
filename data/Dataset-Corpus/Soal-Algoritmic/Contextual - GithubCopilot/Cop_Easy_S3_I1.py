def main(s: str, k: int) -> int:
    left = 0
    zeros = 0
    ones = 0
    result = 0

    for right, ch in enumerate(s):
        if ch == "0":
            zeros += 1
        else:
            ones += 1

        while zeros > k and ones > k:
            if s[left] == "0":
                zeros -= 1
            else:
                ones -= 1
            left += 1

        result += right - left + 1

    return result
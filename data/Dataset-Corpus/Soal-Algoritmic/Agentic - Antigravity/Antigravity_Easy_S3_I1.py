def numberOfSubstrings(s: str, k: int) -> int:
    n = len(s)
    left = 0
    count = [0, 0]
    total = 0

    for right in range(n):
        count[int(s[right])] += 1

        while count[0] > k and count[1] > k:
            count[int(s[left])] -= 1
            left += 1

        total += right - left + 1

    return total

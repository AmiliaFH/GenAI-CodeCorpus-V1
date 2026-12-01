def numberOfSubstrings(s: str, k: int) -> int:
    n = len(s)
    count = {'0': 0, '1': 0}
    left = 0
    total = 0

    for right in range(n):
        count[s[right]] += 1

        while count['0'] > k and count['1'] > k:
            count[s[left]] -= 1
            left += 1

        total += right - left + 1

    return total

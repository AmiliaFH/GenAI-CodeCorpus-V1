def countKConstraintSubstrings(s: str, k: int) -> int:
    left = 0
    count0 = 0
    count1 = 0
    result = 0

    for right, ch in enumerate(s):
        if ch == '0':
            count0 += 1
        else:
            count1 += 1

        while count0 > k and count1 > k:
            if s[left] == '0':
                count0 -= 1
            else:
                count1 -= 1
            left += 1

        result += right - left + 1

    return result
def solve(s: str, k: int) -> int:
    zero_count = 0
    one_count = 0
    left = 0
    result = 0

    for right, ch in enumerate(s):
        if ch == "0":
            zero_count += 1
        else:
            one_count += 1

        while min(zero_count, one_count) > k:
            if s[left] == "0":
                zero_count -= 1
            else:
                one_count -= 1
            left += 1

        result += right - left + 1

    return result
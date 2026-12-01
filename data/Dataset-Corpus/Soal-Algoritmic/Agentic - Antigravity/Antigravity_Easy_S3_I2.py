def count_k_constraint_substrings(s: str, k: int) -> int:
    n = len(s)
    count = [0, 0]  # count[0] = jumlah '0', count[1] = jumlah '1'
    left = 0
    total = 0

    for right in range(n):
        count[int(s[right])] += 1

        while count[0] > k and count[1] > k:
            count[int(s[left])] -= 1
            left += 1

        total += right - left + 1

    return total


if __name__ == "__main__":
    print(count_k_constraint_substrings("10101", 1))   # 12
    print(count_k_constraint_substrings("1010101", 2))  # 25
    print(count_k_constraint_substrings("11111", 1))    # 15

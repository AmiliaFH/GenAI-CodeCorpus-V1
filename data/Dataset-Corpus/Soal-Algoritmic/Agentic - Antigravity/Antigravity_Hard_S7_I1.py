def minOperations(s: str) -> int:
    cnt = [0] * 26
    for ch in s:
        cnt[ord(ch) - 97] += 1

    n = len(s)
    max_c = max(cnt)
    best = n

    for k in range(1, max_c + 1):
        base0 = cnt[0]
        base1 = abs(cnt[0] - k)
        dp = [base0, base1]
        surplus = [cnt[0], max(cnt[0] - k, 0)]

        for i in range(1, 26):
            c = cnt[i]
            nb0 = c
            nb1 = abs(c - k)
            deficit1 = max(k - c, 0)

            new0 = min(dp[0] + nb0, dp[1] + nb0)
            new1 = min(
                dp[0] + nb1 - min(surplus[0], deficit1),
                dp[1] + nb1 - min(surplus[1], deficit1),
            )

            dp = [new0, new1]
            surplus = [c, max(c - k, 0)]

        best = min(best, dp[0], dp[1])

    return best


if __name__ == "__main__":
    print(minOperations("acab"))
    print(minOperations("wddw"))
    print(minOperations("aaabc"))

def solution(s: str, t: int) -> int:
    MOD = 10**9 + 7
    dp = [1] * 26

    for _ in range(t):
        new_dp = [0] * 26
        for i in range(25):
            new_dp[i] = dp[i + 1]
        new_dp[25] = (dp[0] + dp[1]) % MOD
        dp = [value % MOD for value in new_dp]

    ans = 0
    for ch in s:
        ans = (ans + dp[ord(ch) - ord('a')]) % MOD
    return ans

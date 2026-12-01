def lengthAfterTransformations(s: str, t: int) -> int:
    MOD = 10**9 + 7

    dp = [1] * 26
    for _ in range(t):
        ndp = [0] * 26
        for i in range(25):
            ndp[i] = dp[i + 1]
        ndp[25] = (dp[0] + dp[1]) % MOD
        dp = ndp

    ans = 0
    for ch in s:
        ans = (ans + dp[ord(ch) - ord('a')]) % MOD
    return ans
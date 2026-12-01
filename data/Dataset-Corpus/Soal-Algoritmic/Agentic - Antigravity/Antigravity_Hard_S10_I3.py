class Solution:
    def largestPalindrome(self, n: int, k: int) -> str:
        half = (n + 1) // 2

        weights = []
        for i in range(half):
            j = n - 1 - i
            if i == j:
                w = pow(10, i, k)
            else:
                w = (pow(10, i, k) + pow(10, j, k)) % k
            weights.append(w)

        dp = [None] * (half + 1)
        dp[half] = {0}
        for i in range(half - 1, -1, -1):
            w = weights[i]
            s = set()
            for d in range(10):
                base = (d * w) % k
                for r in dp[i + 1]:
                    s.add((base + r) % k)
            dp[i] = s

        digits = [0] * half
        rem = 0
        for i in range(half):
            w = weights[i]
            lo = 1 if i == 0 else 0
            for d in range(9, lo - 1, -1):
                new_rem = (rem + d * w) % k
                need = (-new_rem) % k
                if need in dp[i + 1]:
                    digits[i] = d
                    rem = new_rem
                    break

        if n % 2 == 0:
            mirror = digits[::-1]
        else:
            mirror = digits[:-1][::-1]

        return ''.join(map(str, digits + mirror))


if __name__ == "__main__":
    sol = Solution()
    print(sol.largestPalindrome(3, 5))   # "595"
    print(sol.largestPalindrome(1, 4))   # "8"
    print(sol.largestPalindrome(5, 6))   # "89898"

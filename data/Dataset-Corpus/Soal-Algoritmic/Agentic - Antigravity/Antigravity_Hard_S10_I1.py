class Solution:
    def largestPalindrome(self, n: int, k: int) -> str:
        if n == 1:
            for d in range(9, 0, -1):
                if d % k == 0:
                    return str(d)

        h = (n + 1) // 2
        pow10 = [1] * n
        for e in range(1, n):
            pow10[e] = (pow10[e - 1] * 10) % k

        is_odd = n % 2 == 1
        mid_exp = (n - 1) // 2

        w = [0] * h
        for i in range(h):
            if is_odd and i == h - 1:
                w[i] = pow10[mid_exp] % k
            else:
                w[i] = (pow10[n - 1 - i] + pow10[i]) % k

        reach = [None] * (h + 1)
        reach[h] = {0}
        for i in range(h - 1, -1, -1):
            lo = 1 if i == 0 else 0
            prev = reach[i + 1]
            s = set()
            for d in range(lo, 10):
                val = (d * w[i]) % k
                for p in prev:
                    s.add((val + p) % k)
            reach[i] = s

        digits = [0] * h
        acc = 0
        for i in range(h):
            lo = 1 if i == 0 else 0
            for d in range(9, lo - 1, -1):
                val = (acc + d * w[i]) % k
                need = (-val) % k
                if need in reach[i + 1]:
                    digits[i] = d
                    acc = val
                    break

        half_str = ''.join(map(str, digits))
        if is_odd:
            return half_str + half_str[-2::-1]
        return half_str + half_str[::-1]


def main():
    sol = Solution()
    print(sol.largestPalindrome(3, 5))
    print(sol.largestPalindrome(1, 4))
    print(sol.largestPalindrome(5, 6))


if __name__ == "__main__":
    main()

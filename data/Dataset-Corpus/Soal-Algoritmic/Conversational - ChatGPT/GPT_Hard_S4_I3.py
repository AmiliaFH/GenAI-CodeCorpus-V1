def main(n, k):
    import math

    factorial = [1] * (n + 1)
    for i in range(1, n + 1):
        factorial[i] = factorial[i - 1] * i

    valid_counts = set()
    half_len = n // 2

    def process_half(half_digits):
        if n % 2 == 0:
            s = ''.join(half_digits + half_digits[::-1])
            if int(s) % k == 0:
                cnt = [0] * 10
                for ch in s:
                    cnt[ord(ch) - 48] += 1
                valid_counts.add(tuple(cnt))
        else:
            for center in range(10):
                s = ''.join(half_digits) + str(center) + ''.join(half_digits[::-1])
                if s[0] != '0' and int(s) % k == 0:
                    cnt = [0] * 10
                    for ch in s:
                        cnt[ord(ch) - 48] += 1
                    valid_counts.add(tuple(cnt))

    if half_len == 0:
        for d in range(1, 10):
            if d % k == 0:
                valid_counts.add(tuple(1 if i == d else 0 for i in range(10)))
    else:
        half = [0] * half_len

        def dfs(pos):
            if pos == half_len:
                process_half(half)
                return
            start = 1 if pos == 0 else 0
            for d in range(start, 10):
                half[pos] = d
                dfs(pos + 1)

        dfs(0)

    ans = 0

    for cnt in valid_counts:
        total = factorial[n]
        for c in cnt:
            total //= factorial[c]

        if cnt[0] > 0:
            bad = factorial[n - 1]
            bad //= factorial[cnt[0] - 1]
            for i in range(1, 10):
                bad //= factorial[cnt[i]]
            total -= bad

        ans += total

    return ans
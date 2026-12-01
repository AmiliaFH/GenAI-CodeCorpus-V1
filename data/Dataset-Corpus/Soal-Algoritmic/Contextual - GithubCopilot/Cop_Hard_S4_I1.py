from math import factorial

def count_good_integers(n, k):
    fact = [factorial(i) for i in range(n + 1)]

    def permutations_without_leading_zero(freq):
        total = fact[n]
        for c in freq:
            total //= factorial(c)
        if freq[0] == 0:
            return total
        invalid = fact[n - 1]
        invalid //= factorial(freq[0] - 1)
        for d in range(1, 10):
            invalid //= factorial(freq[d])
        return total - invalid

    def palindrome_exists(freq):
        odd_digits = [d for d, c in enumerate(freq) if c % 2 == 1]
        if n % 2 == 0:
            if odd_digits:
                return False
        else:
            if len(odd_digits) != 1:
                return False
        half = [c // 2 for c in freq]
        half_len = sum(half)
        center = odd_digits[0] if odd_digits else None

        if half_len == 0:
            if center is None:
                return False
            if center == 0:
                return False
            return center % k == 0

        def check_sequence(counts, sequence):
            mod = 0
            for d in sequence:
                mod = (mod * 10 + d) % k
            if center is not None:
                mod = (mod * 10 + center) % k
            for d in reversed(sequence):
                mod = (mod * 10 + d) % k
            return mod == 0

        def dfs(pos, counts, sequence):
            if pos == half_len:
                return check_sequence(counts, sequence)
            for d in range(10):
                if counts[d] == 0:
                    continue
                if pos == 0 and d == 0:
                    continue
                counts[d] -= 1
                sequence.append(d)
                if dfs(pos + 1, counts, sequence):
                    return True
                sequence.pop()
                counts[d] += 1
            return False

        return dfs(0, half[:], [])

    answer = 0
    freq = [0] * 10

    def build_freq(digit, remaining):
        nonlocal answer
        if digit == 10:
            if remaining == 0 and palindrome_exists(freq):
                answer += permutations_without_leading_zero(freq)
            return
        for count in range(remaining + 1):
            freq[digit] = count
            build_freq(digit + 1, remaining - count)
        freq[digit] = 0

    build_freq(0, n)
    return answer

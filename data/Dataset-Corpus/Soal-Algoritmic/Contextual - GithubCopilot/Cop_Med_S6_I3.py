def main(s: str, t: int) -> int:
    MOD = 10**9 + 7
    counts = [0] * 26
    for ch in s:
        counts[ord(ch) - 97] += 1

    for _ in range(t):
        new_counts = [0] * 26
        for i, cnt in enumerate(counts):
            if cnt == 0:
                continue
            if i == 25:
                new_counts[0] = (new_counts[0] + cnt) % MOD
                new_counts[1] = (new_counts[1] + cnt) % MOD
            else:
                new_counts[i + 1] = (new_counts[i + 1] + cnt) % MOD
        counts = new_counts

    return sum(counts) % MOD

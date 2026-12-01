from collections import Counter

def main(nums, k):
    MOD = 10**9 + 7
    if not nums or k <= 0:
        return 0

    freq = Counter(nums)
    values = sorted(freq)
    counts = [freq[v] for v in values]
    m = len(values)

    inv = [0] * (k + 1)
    if k >= 1:
        inv[1] = 1
        for i in range(2, k + 1):
            inv[i] = MOD - (MOD // i) * inv[MOD % i] % MOD

    def build_comb(n):
        arr = [0] * (k + 1)
        arr[0] = 1
        lim = min(k, n)
        for t in range(1, lim + 1):
            arr[t] = arr[t - 1] * (n - t + 1) % MOD * inv[t] % MOD
        return arr

    ans = 0

    prefix_before = 0
    prev_prefix = [0] * (k + 1)
    prev_prefix[0] = 1
    for i, c in enumerate(counts):
        prefix_now = prefix_before + c
        curr_prefix = build_comb(prefix_now)
        lim = min(k, prefix_now)
        for t in range(1, lim + 1):
            ans = (ans + values[i] * ((curr_prefix[t] - prev_prefix[t]) % MOD)) % MOD
        prefix_before = prefix_now
        prev_prefix = curr_prefix

    suffix_greater = 0
    prev_suffix = [0] * (k + 1)
    prev_suffix[0] = 1
    for i in range(m - 1, -1, -1):
        suffix_now = suffix_greater + counts[i]
        curr_suffix = build_comb(suffix_now)
        lim = min(k, suffix_now)
        for t in range(1, lim + 1):
            ans = (ans + values[i] * ((curr_suffix[t] - prev_suffix[t]) % MOD)) % MOD
        suffix_greater = suffix_now
        prev_suffix = curr_suffix

    return ans % MOD
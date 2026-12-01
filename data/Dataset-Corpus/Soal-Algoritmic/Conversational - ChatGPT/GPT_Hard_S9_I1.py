def count_almost_equal_pairs(nums):
    from collections import Counter

    MAX_LEN = 7
    freq = Counter()
    ans = 0

    for num in nums:
        s = list(str(num).zfill(MAX_LEN))
        seen = {''.join(s)}

        # At most one swap
        for i in range(MAX_LEN):
            for j in range(i + 1, MAX_LEN):
                s[i], s[j] = s[j], s[i]
                seen.add(''.join(s))
                s[i], s[j] = s[j], s[i]

        # At most two swaps
        first_level = list(seen)
        for state in first_level:
            s = list(state)
            for i in range(MAX_LEN):
                for j in range(i + 1, MAX_LEN):
                    s[i], s[j] = s[j], s[i]
                    seen.add(''.join(s))
                    s[i], s[j] = s[j], s[i]

        for state in seen:
            ans += freq[state]

        freq[''.join(s)] += 1

    return ans
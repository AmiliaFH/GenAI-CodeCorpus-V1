def min_operations(s: str) -> int:
    from collections import Counter

    freq = [0] * 26
    for ch in s:
        freq[ord(ch) - ord('a')] += 1

    n = len(s)
    max_freq = max(freq)
    answer = n  # Delete all characters.

    for k in range(1, max_freq + 1):
        # dp[i] = minimum adjustment cost for the first i letters,
        # with letter i-1 forced to have frequency 0.
        INF = 10**18
        dp = [INF] * 27
        dp[0] = 0

        for i in range(26):
            if dp[i] == INF:
                continue

            # Keep this letter absent: delete all its occurrences.
            dp[i + 1] = min(dp[i + 1], dp[i])

            # Make a contiguous run [i, j] have frequency k.
            carry = 0
            selected_cost = 0
            original_count = 0

            for j in range(i, 26):
                total = carry + freq[j]
                original_count += freq[j]

                if total < k:
                    selected_cost += k - total
                    carry = 0
                else:
                    carry = total - k
                    selected_cost += carry

                # Excess characters carried out of the run must be deleted.
                run_cost = selected_cost + carry
                delta = run_cost - original_count

                # The next character must be absent to separate runs.
                if j == 25:
                    dp[26] = min(dp[26], dp[i] + delta)
                else:
                    dp[j + 2] = min(dp[j + 2], dp[i] + delta)

        answer = min(answer, n + dp[26])

    return answer
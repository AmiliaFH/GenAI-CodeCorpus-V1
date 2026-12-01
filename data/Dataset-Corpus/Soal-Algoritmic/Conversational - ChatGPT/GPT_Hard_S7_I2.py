def minOperations(s: str) -> int:
    freq = [0] * 26

    for ch in s:
        freq[ord(ch) - ord('a')] += 1

    max_freq = max(freq)
    answer = len(s)

    for target in range(1, max_freq + 1):
        dp = {0: 0}

        for count in freq:
            next_dp = {}

            for carry, cost in dp.items():
                total = count + carry

                # Delete this character or change it to the next letter.
                new_carry = total
                new_cost = cost + total
                next_dp[new_carry] = min(
                    next_dp.get(new_carry, float('inf')),
                    new_cost
                )

                # Make this character occur exactly `target` times.
                diff = total - target

                if diff >= 0:
                    new_carry = diff
                    new_cost = cost + diff
                else:
                    new_carry = 0
                    new_cost = cost - diff

                next_dp[new_carry] = min(
                    next_dp.get(new_carry, float('inf')),
                    new_cost
                )

            dp = next_dp

        answer = min(answer, min(dp.values()))

    return answer
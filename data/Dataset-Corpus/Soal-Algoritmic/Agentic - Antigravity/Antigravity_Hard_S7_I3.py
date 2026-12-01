def minOperations(s: str) -> int:
    n = len(s)
    cnt = [0] * 26
    for ch in s:
        cnt[ord(ch) - 97] += 1

    max_count = max(cnt)
    best = n  # baseline: hapus semua karakter (k = 0)

    for k in range(0, max_count + 1):
        cost_on0 = abs(cnt[0] - k)
        cost_off0 = cnt[0]

        dp_on = cost_on0
        dp_off = cost_off0

        prev_surplus_on = max(0, cnt[0] - k)
        prev_surplus_off = cnt[0]

        for i in range(1, 26):
            c = cnt[i]
            cost_on = abs(c - k)
            cost_off = c

            deficit_on = max(0, k - c)
            deficit_off = 0

            save_on_to_on = min(prev_surplus_on, deficit_on)
            save_off_to_on = min(prev_surplus_off, deficit_on)
            save_on_to_off = min(prev_surplus_on, deficit_off)
            save_off_to_off = min(prev_surplus_off, deficit_off)

            new_dp_on = cost_on + min(dp_on - save_on_to_on, dp_off - save_off_to_on)
            new_dp_off = cost_off + min(dp_on - save_on_to_off, dp_off - save_off_to_off)

            dp_on, dp_off = new_dp_on, new_dp_off
            prev_surplus_on = max(0, c - k)
            prev_surplus_off = c

        best = min(best, dp_on, dp_off)

    return best

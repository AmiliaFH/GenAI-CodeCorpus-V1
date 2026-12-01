import bisect


def numberOfValidSelections(nums):
    n = len(nums)
    total = sum(nums)

    # If every element is already 0, any position/direction trivially works.
    if total == 0:
        return 2 * n

    nz = [i for i in range(n) if nums[i] > 0]

    # Build a doubly linked list over the nonzero positions.
    # Sentinels: -1 = off the left edge, n = off the right edge.
    orig_next = [0] * n
    orig_prev = [0] * n
    for idx, pos in enumerate(nz):
        orig_prev[pos] = nz[idx - 1] if idx > 0 else -1
        orig_next[pos] = nz[idx + 1] if idx < len(nz) - 1 else n

    count = 0

    for s in range(n):
        if nums[s] != 0:
            continue

        for direction in (1, -1):
            if direction == 1:
                idx = bisect.bisect_right(nz, s)
                start = nz[idx] if idx < len(nz) else n
            else:
                idx = bisect.bisect_left(nz, s) - 1
                start = nz[idx] if idx >= 0 else -1

            # Exits immediately without touching any positive cell -> invalid
            if start == n or start == -1:
                continue

            vals = nums.copy()
            next_pos = orig_next.copy()
            prev_pos = orig_prev.copy()
            remaining = total
            curr = start
            d = direction

            while 0 <= curr < n:
                vals[curr] -= 1
                remaining -= 1
                d = -d

                if vals[curr] == 0:
                    p, nx = prev_pos[curr], next_pos[curr]
                    if p != -1:
                        next_pos[p] = nx
                    if nx != n:
                        prev_pos[nx] = p

                curr = next_pos[curr] if d == 1 else prev_pos[curr]

            if remaining == 0:
                count += 1

    return count


if __name__ == "__main__":
    print(numberOfValidSelections([1, 0, 2, 0, 3]))  # Expected: 2
    print(numberOfValidSelections([2, 3, 4, 0, 4, 1, 0]))  # Expected: 0

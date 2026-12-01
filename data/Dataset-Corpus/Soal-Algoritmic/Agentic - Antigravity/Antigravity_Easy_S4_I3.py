from typing import List


def count_valid_selections(nums: List[int]) -> int:
    n = len(nums)

    def find(ptr: List[int], i: int) -> int:
        root = i
        while ptr[root] != root:
            root = ptr[root]
        while ptr[i] != root:
            ptr[i], i = root, ptr[i]
        return root

    valid_count = 0

    for start in range(n):
        if nums[start] != 0:
            continue
        for direction in (1, -1):
            arr = nums[:]

            # next_ptr[i]: jump pointer to nearest index >= i with arr[i] != 0 (or n)
            next_ptr = list(range(n + 1))
            for i in range(n):
                if arr[i] == 0:
                    next_ptr[i] = i + 1

            # prev_ptr[i+1]: jump pointer to nearest index <= i with arr[i] != 0 (or -1)
            prev_ptr = list(range(n + 1))
            for i in range(n):
                if arr[i] == 0:
                    prev_ptr[i + 1] = i

            pos, d = start, direction

            while True:
                if d == 1:
                    hit = find(next_ptr, pos)
                    out_of_range = hit == n
                else:
                    hit = find(prev_ptr, pos + 1) - 1
                    out_of_range = hit == -1

                if out_of_range:
                    break

                arr[hit] -= 1
                if arr[hit] == 0:
                    next_ptr[hit] = find(next_ptr, hit + 1)
                    prev_ptr[hit + 1] = find(prev_ptr, hit)

                d = -d
                pos = hit + d

            if all(v == 0 for v in arr):
                valid_count += 1

    return valid_count


if __name__ == "__main__":
    print(count_valid_selections([1, 0, 2, 0, 3]))  # 2
    print(count_valid_selections([2, 3, 4, 0, 4, 1, 0]))  # 0

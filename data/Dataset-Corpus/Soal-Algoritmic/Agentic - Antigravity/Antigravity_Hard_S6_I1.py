from typing import List


def sumOfGoodSubsequences(nums: List[int]) -> int:
    MOD = 10 ** 9 + 7

    cnt = {}
    total = {}

    for x in nums:
        prev_cnt = cnt.get(x - 1, 0)
        prev_total = total.get(x - 1, 0)
        next_cnt = cnt.get(x + 1, 0)
        next_total = total.get(x + 1, 0)

        new_cnt = (1 + prev_cnt + next_cnt) % MOD
        new_total = (x * new_cnt + prev_total + next_total) % MOD

        cnt[x] = (cnt.get(x, 0) + new_cnt) % MOD
        total[x] = (total.get(x, 0) + new_total) % MOD

    return sum(total.values()) % MOD


if __name__ == "__main__":
    print(sumOfGoodSubsequences([1, 2, 1]))  # 14
    print(sumOfGoodSubsequences([3, 4, 5]))  # 40

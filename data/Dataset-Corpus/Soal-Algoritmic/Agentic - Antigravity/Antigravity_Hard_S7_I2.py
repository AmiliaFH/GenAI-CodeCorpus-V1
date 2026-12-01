import numpy as np

INF = 1 << 50


def min_operations(s: str) -> int:
    n = len(s)
    cnt = np.zeros(26, dtype=np.int64)
    for ch in s:
        cnt[ord(ch) - 97] += 1
    maxc = int(cnt.max())
    if maxc == 0:
        return 0

    def cost(k: int) -> int:
        if k == 0:
            return n
        dp = np.full(k + 1, INF, dtype=np.int64)
        dp[0] = 0
        s_arr = np.arange(k + 1, dtype=np.int64)

        for i in range(25):
            ci = int(cnt[i])
            g = dp + ci + s_arr
            h = dp + np.abs(ci + s_arr - k)

            sg = np.minimum.accumulate(g[::-1])[::-1]
            sh = np.minimum.accumulate(h[::-1])[::-1]

            idx0 = np.maximum(0, s_arr - ci)
            v0 = sg[idx0]

            raw1 = k + s_arr - ci
            idx1 = np.where(s_arr == 0, 0, np.maximum(raw1, 0))
            idx1 = np.minimum(idx1, k)
            v1 = sh[idx1]
            invalid = (s_arr > 0) & (raw1 > k)
            v1 = np.where(invalid, INF, v1)

            dp = np.minimum(v0, v1)

        ci = int(cnt[25])
        avail = ci + s_arr
        cost_p = dp + np.abs(avail - k)
        cost_np = dp + avail
        best = np.minimum(cost_p, cost_np)
        return int(best.min())

    ans = cost(0)
    candidates = {0}
    for c in cnt:
        c = int(c)
        if c > 0:
            for d in range(-26, 27):
                v = c + d
                if 0 < v <= maxc:
                    candidates.add(v)
    for k in candidates:
        v = cost(k)
        if v < ans:
            ans = v

    return ans


class Solution:
    def makeStringGood(self, s: str) -> int:
        return min_operations(s)


if __name__ == "__main__":
    print(min_operations("acab"))    # 1
    print(min_operations("wddw"))    # 0
    print(min_operations("aaabc"))   # 2

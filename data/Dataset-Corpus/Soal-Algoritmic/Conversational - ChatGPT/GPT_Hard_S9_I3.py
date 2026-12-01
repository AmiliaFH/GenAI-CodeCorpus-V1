def count_almost_equal_pairs(nums):
    from collections import defaultdict

    def generate_variants(num):
        s = list(str(num))
        variants = {num}
        n = len(s)

        first = set()

        for i in range(n):
            for j in range(i + 1, n):
                s[i], s[j] = s[j], s[i]
                first.add(int("".join(s)))
                s[i], s[j] = s[j], s[i]

        variants.update(first)

        for value in first:
            t = list(str(value).zfill(n))
            for i in range(n):
                for j in range(i + 1, n):
                    t[i], t[j] = t[j], t[i]
                    variants.add(int("".join(t)))
                    t[i], t[j] = t[j], t[i]

        return variants

    count = defaultdict(int)
    answer = 0

    for num in nums:
        for candidate in generate_variants(num):
            answer += count[candidate]
        count[num] += 1

    return answer
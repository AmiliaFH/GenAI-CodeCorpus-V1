def main(nums):
    from collections import defaultdict

    max_len = max(len(str(x)) for x in nums)
    count = defaultdict(int)
    answer = 0

    def generate(s):
        seen = {s}
        states = [s]

        for _ in range(2):
            new_states = []
            for cur in states:
                chars = list(cur)
                n = len(chars)

                for i in range(n):
                    for j in range(i + 1, n):
                        if chars[i] == chars[j]:
                            continue

                        chars[i], chars[j] = chars[j], chars[i]
                        nxt = ''.join(chars)

                        if nxt not in seen:
                            seen.add(nxt)
                            new_states.append(nxt)

                        chars[i], chars[j] = chars[j], chars[i]

            states = new_states

        return seen

    for num in nums:
        s = str(num).zfill(max_len)

        for state in generate(s):
            answer += count[state]

        count[s] += 1

    return answer
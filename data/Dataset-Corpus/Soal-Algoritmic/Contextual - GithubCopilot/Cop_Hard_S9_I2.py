def solution(nums):
    n = len(nums)
    if n < 2:
        return 0
    value_masks = {}
    states = []
    for i, num in enumerate(nums):
        s = str(num)
        l = len(s)
        costs = {int(s): 0}
        chars = list(s)
        for a in range(l):
            for b in range(a + 1, l):
                chars[a], chars[b] = chars[b], chars[a]
                v1 = int(''.join(chars))
                if costs.get(v1, 3) > 1:
                    costs[v1] = 1
                for c in range(l):
                    for d in range(c + 1, l):
                        chars[c], chars[d] = chars[d], chars[c]
                        v2 = int(''.join(chars))
                        if costs.get(v2, 3) > 2:
                            costs[v2] = 2
                        chars[c], chars[d] = chars[d], chars[c]
                chars[a], chars[b] = chars[b], chars[a]
        states.append(costs)
        for v, c in costs.items():
            masks = value_masks.get(v)
            if masks is None:
                masks = [0, 0, 0]
                value_masks[v] = masks
            masks[c] |= 1 << i
    total = 0
    for i, costs in enumerate(states):
        mask = 0
        for v, c in costs.items():
            masks = value_masks[v]
            if c == 0:
                mask |= masks[0] | masks[1] | masks[2]
            elif c == 1:
                mask |= masks[0] | masks[1]
            else:
                mask |= masks[0]
        mask &= ~(1 << i)
        mask &= ~((1 << (i + 1)) - 1)
        total += mask.bit_count()
    return total

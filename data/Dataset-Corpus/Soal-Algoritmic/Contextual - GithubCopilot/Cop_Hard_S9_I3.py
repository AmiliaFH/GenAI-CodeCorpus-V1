def solution(nums):
	from collections import defaultdict, deque

	def reachable_values(s):
		seen = set([s])
		q = deque([(s, 0)])
		while q:
			cur, d = q.popleft()
			if d == 2:
				continue
			L = len(cur)
			for i in range(L):
				for j in range(i + 1, L):
					lst = list(cur)
					lst[i], lst[j] = lst[j], lst[i]
					nxt = "".join(lst)
					if nxt not in seen:
						seen.add(nxt)
						q.append((nxt, d + 1))
		vals = set()
		for t in seen:
			v = t.lstrip('0')
			vals.add(int(v) if v != '' else 0)
		return vals

	n = len(nums)
	str_nums = [str(x) for x in nums]
	reach_sets = [None] * n
	for i, s in enumerate(str_nums):
		reach_sets[i] = reachable_values(s)

	value_to_indices = defaultdict(list)
	ans = 0
	for i in range(n):
		seen_prev = set()
		for v in reach_sets[i]:
			for j in value_to_indices.get(v, ()): 
				seen_prev.add(j)
		ans += len(seen_prev)
		for v in reach_sets[i]:
			value_to_indices[v].append(i)
	return ans


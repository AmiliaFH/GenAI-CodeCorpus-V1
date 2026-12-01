def solution(n: int, k: int) -> str:
	if k == 1:
		return "9" * n
	m = (n + 1) // 2
	# precompute 10^e mod k for e up to n-1
	pow10 = [1] * max(1, n)
	for e in range(1, n):
		pow10[e] = (pow10[e - 1] * 10) % k
	# compute coefficients c_i for each digit of the first half (h_0..h_{m-1}, h_0 most significant)
	c = [0] * m
	for i in range(m):
		j = n - 1 - i
		if i == j:  # center digit in odd-length palindrome
			c[i] = pow10[i] % k
		else:
			c[i] = (pow10[i] + pow10[j]) % k
	# DP: dp[pos] = bytearray of reachable residues for suffix starting at pos (pos in [0..m])
	dp = [bytearray(k) for _ in range(m + 1)]
	dp[m][0] = 1
	# build from rightmost position to leftmost
	for pos in range(m - 1, -1, -1):
		coef = c[pos]
		lo = 1 if pos == 0 else 0
		for r_next in range(k):
			if not dp[pos + 1][r_next]:
				continue
			base = r_next
			for d in range(lo, 10):
				r = (d * coef + base) % k
				dp[pos][r] = 1
	# If no completion gives total residue 0, no answer
	if not dp[0][0]:
		return ""
	# Greedy construct the largest lexicographic (thus numeric) first half
	res_digits = []
	pref = 0
	for pos in range(0, m):
		coef = c[pos]
		lo = 1 if pos == 0 else 0
		chosen = None
		for d in range(9, lo - 1, -1):
			need = (- (pref + d * coef)) % k
			if dp[pos + 1][need]:
				chosen = d
				break
		if chosen is None:
			return ""
		res_digits.append(str(chosen))
		pref = (pref + chosen * coef) % k
	H = "".join(res_digits)
	if n % 2 == 0:
		ans = H + H[::-1]
	else:
		ans = H + H[:-1][::-1]
	return ans

if __name__ == "__main__":
	# quick example runs
	print(solution(3, 5))
	print(solution(1, 4))
	print(solution(5, 6))


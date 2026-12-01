def main(s: str) -> int:
    freq = {}
    for ch in s:
        freq[ch] = freq.get(ch, 0) + 1

    odd_max = 0
    even_max = 0
    for count in freq.values():
        if count % 2 == 1:
            odd_max = max(odd_max, count)
        else:
            even_max = max(even_max, count)

    return odd_max - even_max

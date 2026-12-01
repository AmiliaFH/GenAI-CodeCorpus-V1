def main(s: str) -> int:
    freq = {}
    for ch in s:
        freq[ch] = freq.get(ch, 0) + 1

    odd_max = max(count for count in freq.values() if count % 2 == 1)
    even_max = max(count for count in freq.values() if count % 2 == 0)
    return odd_max - even_max

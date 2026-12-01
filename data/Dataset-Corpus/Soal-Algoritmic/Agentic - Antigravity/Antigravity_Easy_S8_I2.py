def get_stable_mountains(height, threshold):
    return [i for i in range(1, len(height)) if height[i - 1] > threshold]


if __name__ == "__main__":
    print(get_stable_mountains([1, 2, 3, 4, 5], 2))       # [3, 4]
    print(get_stable_mountains([10, 1, 10, 1, 10], 3))    # [1, 3]
    print(get_stable_mountains([10, 1, 10, 1, 10], 10))   # []

def get_stable_mountains(height, threshold):
    return [i for i in range(1, len(height)) if height[i - 1] > threshold]

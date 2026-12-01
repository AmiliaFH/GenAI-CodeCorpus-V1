from typing import List

def stableMountains(height: List[int], threshold: int) -> List[int]:
    return [i for i in range(1, len(height)) if height[i - 1] > threshold]
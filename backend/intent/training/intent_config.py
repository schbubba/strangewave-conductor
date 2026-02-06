


from dataclasses import dataclass
from typing import Callable
from train.random_list import RandomList


@dataclass
class IntentConfig:
    weight: float
    generate: Callable[[int], RandomList]
    min_count: int = 0
    complexity: float = 1.0
    rows_per_unit: int = 1
from collections import Counter
import json
from dataclasses import dataclass
from typing import Dict, List
from dacite import from_dict


class Dataset:
    def __init__(self, rows: List["DatasetRow"] | None = None):
        self.rows = rows or []

    @classmethod
    def load(cls, path: str) -> "Dataset":
        with open(path, "r", encoding="utf-8") as file:
            lines = file.readlines()

        rows = []
        for line in lines:
            data = json.loads(line)
            rows.append(DatasetRow.from_dict(data))

        return cls(rows)
    
    def total_rows(self) -> int:
        return len(self.rows)

    def intent_counts(self) -> Counter:
        return Counter(row.intent for row in self.rows)

    def intent_percentages(self) -> Dict[str, float]:
        total = self.total_rows()
        return {
            intent: (count / total) * 100
            for intent, count in self.intent_counts().items()
        }

    def sample_by_intent(self, intent: str, k: int = 5) -> List["DatasetRow"]:
        return [row for row in self.rows if row.intent == intent][:k]


@dataclass(frozen=True)
class DatasetRow:
    text: str
    intent: str

    @classmethod
    def from_dict(cls, data: dict) -> "DatasetRow":
        return from_dict(cls, data)

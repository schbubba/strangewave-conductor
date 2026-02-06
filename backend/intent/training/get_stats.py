


import json
from backend.intent.training.dataset import Dataset
dataset = Dataset.load("./.data/train.jsonl")
print(f"Total rows: {dataset.total_rows()}")
print(json.dumps(dataset.intent_percentages(), indent=2))


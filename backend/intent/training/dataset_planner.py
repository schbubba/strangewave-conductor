from dataclasses import dataclass, field
from typing import Dict
from train.intent_config import IntentConfig
from train.random_list import RandomList

@dataclass
class DatasetPlanner:
    total_records: int
    intents: Dict[str, IntentConfig] = field(default_factory=dict)

    def generate(self) -> RandomList:
        rows: RandomList = RandomList()
        allocated_rows = 0

        plan = {}

        for name, cfg in self.intents.items():
            target_rows = int(self.total_records * cfg.weight * cfg.complexity)

            units = target_rows // cfg.rows_per_unit
            if cfg.min_count:
                units = max(units, cfg.min_count)

            plan[name] = units
            allocated_rows += units * cfg.rows_per_unit

        # Normalize if we overshoot
        if allocated_rows > self.total_records:
            scale = self.total_records / allocated_rows
            for name, units in plan.items():
                plan[name] = max(1, int(units * scale))
        # print(f"Plan: {plan}")
        # print(f"Allocated rows: {allocated_rows}")
        # Generate
        for name, units in plan.items():
            cfg = self.intents[name]
            generated = cfg.generate(units)
            # print(f"{name}: requested {units} units, got {len(generated)} rows")
            rows.extend(generated)

        return rows

import os
from train.dataset_planner import DatasetPlanner
from train.intent_generator import IntentGenerator
from train.mistral.intents import *

def generate_data(dataset_path: str, records=None):
    main(dataset_path, records)

def main(dataset_path: str, records=2400):
    total_records = int(records)

    app_count = len(IntentGenerator.get_apps_list())

    generators = [
        send_key_channels_3_9.Generate(weight=0.15, complexity=1.3, min_count=500),
        send_key_channels_10_999.Generate(weight=0.20, complexity=1.3, min_count=500),
        send_key_channels_1000_5999.Generate(weight=0.25, complexity=1.3, min_count=500),
        launch_app.Generate(weight=0.28, complexity=1.2, rows_per_unit=app_count),
        close_app.Generate(weight=0.22, complexity=1.2, rows_per_unit=app_count),
        mute_on.Generate(weight=0.14, complexity=0.8),
        mute_off.Generate(weight=0.14, complexity=0.8),
        power_on.Generate(weight=0.06),
        power_off.Generate(weight=0.06),
        send_key_home.Generate(weight=0.5, complexity=0.6),
        send_key_pause.Generate(weight=0.3, complexity=0.6),
        send_key_play.Generate(weight=0.3, complexity=0.6),
        set_volume.Generate(weight=0.10, complexity=1.2)
    ]
    intents = dict(generators)

    planner = DatasetPlanner(
        total_records=total_records,
        intents=intents
    )

    rows = planner.generate()
    while len(rows) < planner.total_records:
        refill = planner.generate()
        rows.extend(refill)
        # rows.unique()

    while len(rows) > planner.total_records:
        rows.random_remove()

    rows.shuffle()

    data = "\n".join(rows)
    print(f"Saving {len(rows)} rows")
    with open(dataset_path, 'w', encoding='utf-8') as file:
        file.write(data)

if __name__ == "__main__":
    main()
INTENT = "set_volume"

import random
from train.intent_generator import IntentGenerator
from train.random_list import RandomList


class Generate(IntentGenerator):
    tag = "set_volume"
    intent = INTENT

    def generate(count):
        rows: RandomList = RandomList()
        texts: RandomList = RandomList([
            "set volume to {level}",
            "change volume to {level}",
            "volume {level}",
            "make the volume {level}",
            "adjust volume to {level}",
            "turn volume to {level}",
            "set the volume at {level}",
            "put volume at {level}",
        ])
        
        for _ in range(count):
            level = random.randint(0, 100)
            text = texts.random_item.format(level=level)
            output = {
                "intent": INTENT,
                "parameters": [str(level)],
                "confidence": 1.0
            }
            rows.append(IntentGenerator.get_row(text, output))

        return rows

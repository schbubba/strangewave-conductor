INTENT = "power_off"
SUB_INTENT = ""

from train.intent_generator import IntentGenerator
from train.random_list import RandomList


class Generate(IntentGenerator):
    tag = "power_off"
    intent = INTENT

    def generate(count: int = 1000) -> RandomList:
        rows: RandomList = RandomList()
        
        power_off_texts = [
            "power off",
            "turn off the tv",
            "turn the tv off",
            "switch off the tv",
            "shut off the tv",
            "shut down the tv",
            "power down the tv",
            "turn the television off",
            "switch the television off",
            "turn off television",
        ]
        rows.extend(IntentGenerator.generate_list(RandomList(power_off_texts), INTENT, count=count))
        
        return rows

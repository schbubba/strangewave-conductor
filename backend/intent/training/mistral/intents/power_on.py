INTENT = "power_on"
SUB_INTENT = ""

from train.intent_generator import IntentGenerator
from train.random_list import RandomList


class Generate(IntentGenerator):
    tag = "power_on"
    intent = INTENT

    def generate(count: int = 1000) -> RandomList:
        rows: RandomList = RandomList()
        
        power_on_texts = [
            "power on",
            "turn on the tv",
            "turn the tv on",
            "switch on the tv",
            "start the tv",
            "wake the tv",
            "wake up the tv",
            "power the tv on",
            "turn the television on",
            "switch the television on",
        ]
        rows.extend(IntentGenerator.generate_list(RandomList(power_on_texts), INTENT, count=count))
        
        return rows

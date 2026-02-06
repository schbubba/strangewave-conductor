INTENT = "mute_on"
SUB_INTENT = "mute"

from train.intent_generator import IntentGenerator
from train.random_list import RandomList


class Generate(IntentGenerator):
    tag = "mute_on"
    intent = INTENT

    def generate(count: int = 1000) -> RandomList:
        rows: RandomList = RandomList()        
        texts = [
            "mute",
            "mute the tv",
            "mute sound",
            "turn off the sound",
            "turn the sound off",
            "silence the tv",
            "quiet the tv",
            "no sound",
            "mute audio",
            "kill the sound",
            "silence",
            "turn off audio",
            "disable sound",
        ]
        rows.extend(IntentGenerator.generate_list(RandomList(texts), INTENT, count=count))
        
        return rows

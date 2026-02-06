INTENT = "mute_off"
SUB_INTENT = "mute"

from train.intent_generator import IntentGenerator
from train.random_list import RandomList


class Generate(IntentGenerator):
    tag = "mute_off"
    intent = INTENT

    def generate(count: int = 1000) -> RandomList:
        rows: RandomList = RandomList()
        texts = [
            "unmute",
            "unmute the tv",
            "turn on the sound",
            "turn the sound on",
            "sound on",
            "enable sound",
            "restore sound",
            "audio on",
            "turn audio back on",
            "bring back the sound",
            "restore audio",
            "enable audio",
        ]
        rows.extend(IntentGenerator.generate_list(RandomList(texts), INTENT, count=count))
        
        return rows

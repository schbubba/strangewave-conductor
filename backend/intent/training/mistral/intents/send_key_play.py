INTENT = "send_key"
SUB_INTENT = "play"

from train.intent_generator import IntentGenerator
from train.random_list import RandomList

class Generate(IntentGenerator):
    tag = "play"
    intent = INTENT
    
    def generate(count: int = 1000) -> RandomList:
        value = "play"

        rows = RandomList()
        texts: RandomList = RandomList([
            "play",
            "play video",
            "play the show",
            "play the movie",
            "start playback",
            "start playing",
            "resume",
            "resume playback",
            "resume the video",
            "continue",
            "continue playing",
            "keep playing",
            "unpause",
            "play it",
            "play please",
        ])

        for _ in range(count):
            output = {
                "intent": INTENT,
                "parameters": [value]
            }
            rows.append(IntentGenerator.get_row(texts.random_item, output))
        return rows

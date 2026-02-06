INTENT = "send_key"
SUB_INTENT = "pause"

from train.intent_generator import IntentGenerator
from train.random_list import RandomList

class Generate(IntentGenerator):
    tag = "pause"
    intent = INTENT
    
    def generate(count: int = 1000) -> RandomList:
        value = "pause"
        rows = RandomList()
        texts: RandomList = RandomList([
            "pause",
            "pause playback",
            "pause the video",
            "pause the show",
            "pause the movie",
            "pause this",
            "pause it",
            "pause please",
            "stop for a moment",
            "hold on",
            "hold on a second",
            "freeze",
            "freeze playback",
            "pause what I'm watching",
            "pause the stream",
            "pause the content",
        ])

        for _ in range(count):
            output = {
                "intent": INTENT,
                "parameters": [value]
            }
            rows.append(IntentGenerator.get_row(texts.random_item, output))
        return rows

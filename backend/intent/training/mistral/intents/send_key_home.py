INTENT = "send_key"
SUB_INTENT = "home"

from train.intent_generator import IntentGenerator
from train.random_list import RandomList

class Generate(IntentGenerator):
    tag = "home"
    intent = INTENT
    
    def generate(count: int = 1000) -> RandomList:
        value = "home"
        rows = RandomList()
        texts: RandomList = RandomList([
            "home",
            "go home",
            "home screen",
            "main menu",
            "go to the home screen",
            "back to home",
            "return home",
            "take me home",
            "open the home screen",
            "go to main menu",
        ])

        for _ in range(count):
            output = {
                "intent": INTENT,
                "parameters": [value]
            }
            rows.append(IntentGenerator.get_row(texts.random_item, output))
        return rows

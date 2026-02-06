INTENT = "send_key"
SUB_INTENT = "channels_1000-5999"

from train.intent_generator import IntentGenerator
from train.random_list import RandomList

class Generate(IntentGenerator):
    tag = "change_channel_1000-5999"
    intent = INTENT

    def generate(count: int = 50) -> RandomList:
        rows = RandomList()
        texts = RandomList([
            "change channel to {channel}",
            "switch over to {channel}",
            "go to channel {channel}",
            "put on {channel}",
            "flip on {channel}",
            "change station to {channel}",
            "switch station to {channel}",
            "go to station {channel}",
        ])

        min_channel = 1000
        max_channel = 5999  # whatever max channel number you want
        channels = RandomList()

        # randomly pick 'count' channels from the range
        import random
        for _ in range(count):
            channels.append(random.randint(min_channel, max_channel))

        for channel in channels:
            keys = [f"key{d}" for d in str(channel)] + ["enter"]
            output = {
                "intent": INTENT,
                "parameters": keys,
                "confidence": 1.0
            }
            text = texts.random_item.format(channel=channel)
            row = IntentGenerator.get_row(text, output)
            rows.append(row)

        return rows

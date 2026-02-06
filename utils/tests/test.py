import ollama
import asyncio
import json

from backend.env import load_env
from backend.data.db_context import DbContext
from backend.devices.device_manager import DeviceManager

from backend.intent.intent_service import IntentService

# Load the service at API startup

env = load_env()
MODEL_PATH = env.get("MODEL_MERGED_PATH")
intent_service = IntentService(MODEL_PATH)

async def get_prompt(text):
    import time

    start_time = time.time()
    response, raw = intent_service.predict_intent(text, max_new_tokens=50)
    elapsed = time.time() - start_time

    final = response
    try:
        json_response = json.loads(response)
        if json_response["intent"] == "none":
            final = raw
    except json.JSONDecodeError:
        final = raw

    print(f"User input: {text}")
    print(f"Response {final}")
    print(f"Time: {elapsed:.2f}s")

    return final

async def test():
    texts = [
        "Mute the TV",
        "change channel to 3025",
        # "set station to 3030",
        # "put on 2569",
        # "open prime video",
        "launch netflix",
        "open prime video",
        "goto the home screen",
        "set the volume to 20",
        "mute the tv",
        "unmote the tv",
        "can you give me a short sentence about you?"
    ]

    import json
    from backend.intent.training.dataset import Dataset
    dataset = Dataset.load("./data/train.jsonl")
    print(f"Total rows: {dataset.total_rows()}")
    print(json.dumps(dataset.intent_percentages(), indent=2))

    for text in texts:
        await get_prompt(text)

asyncio.run(test())
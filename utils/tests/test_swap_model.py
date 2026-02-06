

from backend.core.fuzzy_match_service import FuzzyMatchService
from backend.intent.intent_service import IntentService
from backend.env import load_env
import time

env = load_env()
model1 = env.get('MODEL_MERGED_PATH1')
model2 = env.get('MODEL_MERGED_PATH2')

fuzzy_service = FuzzyMatchService()
service = IntentService(model1, model2)

def test(text):
    print(f"User input: {text}")
    start_time = time.time()
    start_time_fuzzy = time.time()
    is_command, confidence = fuzzy_service.is_command(text)
    elapsed = time.time() - start_time_fuzzy
    print(f"Fuzzy time: {elapsed:.2f}s")
    print(f"Is command: {is_command}")
    print(f"Confidence: {confidence}")
    start_time_load = time.time()
    if is_command:
        print("Chosing mistral3b")
        service.load_model('intent')
    else:
        print("Chosing mistral7b")
        service.load_model('conversation')
    elapsed = time.time() - start_time_load
    print(f"Model load time: {elapsed:.2f}s")
    start_time_predict = time.time()
    result = service.predict_intent(text)
    elapsed = time.time() - start_time_predict
    print(f"Inference time: {elapsed:.2f}s")
    print(f"mistral3b result: {result}")
    elapsed = time.time() - start_time
    print(f"Total time: {elapsed:.2f}s")


texts = [
    "change the station to 3030",  # Should be high confidence
    "turn up the volume",          # Should be high confidence  
    "can you tell me about you?",  # Should be low confidence
    "what's the weather like?"     # Should be low confidence
]

for text in texts:
    test(text)
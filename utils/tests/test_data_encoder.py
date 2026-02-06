

import json
from backend.intent.training.data_encoder import Applications, DataEncoder, Intents

encoder = DataEncoder()

output = {
    "intent": "send_key",
    "parameters": ["key3", "key0", "key3", "key0", "enter"]
}

original = json.dumps(output)
encoded = encoder.encode_output(output)
decoded = encoder.decode_output(encoded)

print(f"Original: len - {len(original)}: {original}")
print(f"Encoded: len - {len(encoded)}: {encoded}")
print(f"Decoded: len - {len(decoded)}: {decoded}")

output = {
    "intent": "launch_app",
    "parameters": ["prime_video"]
}

original = json.dumps(output)
encoded = encoder.encode_output(output)
decoded = encoder.decode_output(encoded)

print(f"Original: len - {len(original)}: {original}")
print(f"Encoded: len - {len(encoded)}: {encoded}")
print(f"Decoded: len - {len(decoded)}: {decoded}")

output = {
    "intent": "send_key",
    "parameters": ["home"]
}

original = json.dumps(output)
encoded = encoder.encode_output(output)
decoded = encoder.decode_output(encoded)

print(f"Original: len - {len(original)}: {original}")
print(f"Encoded: len - {len(encoded)}: {encoded}")
print(f"Decoded: len - {len(decoded)}: {decoded}")
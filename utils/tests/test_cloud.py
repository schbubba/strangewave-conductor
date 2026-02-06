import os
import requests
import json

SMARTTHINGS_TOKEN = "53af9bff-d59c-4302-a6ae-2123c6fe0d30"

BASE_URL = "https://api.smartthings.com/v1"
HEADERS = {
    "Authorization": f"Bearer {SMARTTHINGS_TOKEN}",
    "Content-Type": "application/json"
}

def pretty(obj):
    print(json.dumps(obj, indent=2))

def list_devices():
    url = f"{BASE_URL}/devices"
    r = requests.get(url, headers=HEADERS)
    r.raise_for_status()
    return r.json()["items"]


def get_device(device_id):
    url = f"{BASE_URL}/devices/{device_id}/status"
    r = requests.get(url, headers=HEADERS)
    r.raise_for_status()
    return r.json()


devices = list_devices()

# print("\n=== Devices ===\n")
# for d in devices:
#     print(f"{d['label']:<25} | {d['deviceId']} | {d['type']}")


device_id = "b16925f8-3dee-c7a9-d944-305e3326d941"
device_info = get_device(device_id)

print("\n=== Device Info ===\n")
pretty(device_info)




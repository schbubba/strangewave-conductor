import asyncio
import json
import requests
from backend.devices.device_registry import DeviceRegistry
from backend.api.api_context import ApiContext
from backend.dto.dnla_browse_response import Container, DIDLLite, Envelope

uuid = "28b07262-22ce-47d3-aec0-61ac767be247"
intent = "browse_directory"
url = "https://192.168.1.63:3030/api/v1/devices/28b07262-22ce-47d3-aec0-61ac767be247/intent"

async def test():
    payload = { "uuid": uuid, "intent": intent, "parameters": { "ObjectID": "324", "parentId": "0" } }

    headers = { 'Content-Type': 'application/json' }
    response = requests.post(
        url=url, 
        headers=headers, 
        json=payload, 
        verify=False)

    if response.status_code == 200:
        obj = response.json()
        print(json.dumps(obj, indent=2))

        
asyncio.run(test())
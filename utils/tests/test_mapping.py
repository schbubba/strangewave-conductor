import asyncio
from backend.data.entities.device_description import Device
from backend.data.db_context import DbContext
from backend.env import load_env

async def get_device_entity(xml):
    env = load_env()
    db_path = env.get("DB_PATH")
    context = DbContext(db_path=db_path)
    await context.initialize()

    device = Device.from_xml(xml)
    await device.save()

path = 'data\\device_cache\\28b07262-22ce-47d3-aec0-61ac767be247\\description.xml'
with open(path, 'r', encoding='utf-8') as file:
    xml = file.read()


asyncio.run(get_device_entity(xml))

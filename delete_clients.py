
import shutil
import asyncio
from backend.api.api_context import ApiContext
from backend.data.entities import *


async def test():
    context = ApiContext()
    await context.initialize()

    clients = await Client.query().all()

    for c in clients:
        await c.delete()

    shutil.rmtree(context.cache_dir)


asyncio.run(test())
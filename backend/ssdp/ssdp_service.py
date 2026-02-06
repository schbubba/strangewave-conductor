import asyncio
from datetime import datetime
import async_ssdp as ssdp_module
import aiohttp
from aiohttp import web, ClientSession, ClientTimeout
from backend.core.cache_control_manager import CacheControlManager
from backend.data.entities import *
from backend.data.db_context import DbContext
import urllib.parse
import backend.dto.device_description as dd
import logging
from backend.base_service import BaseService

from typing import TYPE_CHECKING


logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

class SSDPService(BaseService):

    def __init__(self, context, app: web.Application, cache_manager):
        super().__init__(context)
        self.app = app
        self.devices = {}
        self.ssdp = None
        self.cache_manager = cache_manager

    async def initialize(self):
        """Start discovering ALL SSDP devices on the network"""
        print("Starting SSDP Discovery Service...")

        self.ssdp = ssdp_module.SSDPService("","","")
        self.services.append(self.ssdp)

        # Start SSDP listener
        self.ssdp.subscribe(self.on_message, [ssdp_module.ParsedMessageType.NOTIFY, ssdp_module.ParsedMessageType.RESPONSE])
        await self.ssdp.start_listening()
        
        # Start M-SEARCH loop for all devices
        self.tasks.append(asyncio.create_task(self.msearch_loop()))
        
        print("✓ SSDP Discovery Service initialized")
        print("  Listening for all devices...")

        return await super().initialize()


    async def shutdown(self):
        await self.ssdp.stop_listening()

        await self.cache_manager.shutdown()

    async def msearch_loop(self):
        """Broadcast M-SEARCH for all device types"""
        while True:
            await self.ssdp.broadcast_msearch("ssdp:all")
            await asyncio.sleep(60)

    async def on_message(self, message: ssdp_module.ParsedMessage, addr):
        """Handle incoming SSDP messages - store ALL devices"""
        try:
            await self.cache_manager.on_message(message)
        except Exception as e:
            print(f"Error caching device: {e}")
            import traceback
            traceback.print_exc()


    def list_devices(self):
        """List all discovered devices"""
        devices = []
        info: dd.Device
        for location, info in self.cache_manager.devices.items():
            devices.append({
                "location": location,
                "ip": urllib.parse.urlparse(location).hostname,
                "usn": info.udn,
                "friendly_name": info.friendly_name,
                "model_name": info.model_name,
                "manufacturer": info.manufacturer,
            })
        return devices


# used for main
async def initialize_discovery():
    """Initialize the discovery service"""
    context = DbContext(db_path="./data/testing.db")
    
    await context.initialize()

    discovery = SSDPService(context)
    await discovery.initialize()
    return discovery


async def shutdown_discovery(discovery: SSDPService):
    """Shutdown the discovery service"""
    await discovery.shutdown()


async def main():
    discovery = await initialize_discovery()
    
    print("\n" + "="*50)
    print("SSDP Discovery Service running...")
    print("Discovering ALL devices on network")
    print("Press Ctrl+C to stop")
    print("="*50 + "\n")
    
    try:
        counter = 0
        while True:
            await asyncio.sleep(1)
            counter += 1
            
            # Every 15 seconds, show discovered devices
            if counter % 15 == 0:
                devices = discovery.list_devices()
                print(f"\n--- Discovered {len(devices)} Devices ---")
                
    except KeyboardInterrupt:
        print("\nShutting down...")
    finally:
        await shutdown_discovery(discovery)


if __name__ == "__main__":
    asyncio.run(main())
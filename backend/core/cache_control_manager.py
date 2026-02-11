from ast import List
import asyncio
import aiofiles
from pathlib import Path
from typing import Optional
import aiohttp
from datetime import datetime, timezone
import json
import urllib
from typing import Literal

from pocket_ping import PocketPing
from backend.data.db_context import DbContext
from async_ssdp import ParsedMessage
import os
from backend.core.XSDGenerator.xsd_generator import XSDGenerator
from urllib.parse import urlparse, urljoin
from backend.core.system_info import SystemInfo
from pathvalidate import sanitize_filename
from collections import defaultdict

import backend.dto.device_description as dd
from backend.devices.device_registry import DeviceRegistry

import xml.etree.ElementTree as ET

from backend.data.entities import *
from backend.api.api_context import ApiContext
from backend.base_service import BaseService


FILE_TYPES = Literal["xml", "json", "bmp", "png", "jpg", "txt", "xsd"]

class CacheControlManager(BaseService):

    def __init__(self, context: ApiContext, device_registry: DeviceRegistry, cache_dir):
        super().__init__(context)

        self.url_calls = 0
        self.grouped_devices = {}
        self._device_locks = defaultdict(asyncio.Lock)
        self.devices: dict[dd.DeviceDescription] = {}
        self.device_registry: DeviceRegistry = device_registry
        self.xsd_generator: XSDGenerator = XSDGenerator()
        self.context: ApiContext = context
        self.session: aiohttp.ClientSession = None
        self.cache_dir = os.path.abspath(cache_dir)

        if not os.path.exists(self.cache_dir):
            os.makedirs(self.cache_dir)

    async def initialize(self):
        self.session = aiohttp.ClientSession(
            timeout=aiohttp.ClientTimeout(total=5)
        )
        return await super().initialize()

    async def shutdown(self):
        if self.session:
            await self.session.close()
            
        return await super().shutdown()

    async def on_message(self, message: ParsedMessage) -> tuple[dd.Device, Device]:
        location = message.get_location()
        if not location:
            return

        udn = message.get_usn() or message.get_header("udn")
        server = message.get_header("server")
        cache_control = message.get_cache_control() or 1800
        uuid = await self._get_uuid_from_udn(udn)

        # if not await self._should_cache(udn):
        #     return

        async with self._device_locks[udn]:
            if udn:
                xml, meta = await self._get_description(uuid, udn, server, cache_control, location)
                
                if xml and meta:
                    device = await Device.from_xml(xml, udn)
                    if device:
                        device.apply_meta(meta)

                        # inject interfaces
                        await self._check_for_interfaces(device)

                        await device.save()
                        import backend.dto.device_description as dd
                        description = dd.DeviceDescription.from_xml(xml)
                        path = os.path.join(self.context.cache_dir, f"{description.device.uuid}")
                        # await description.save_json_file(path, indent=2)
                        with open(f"{path}.xml", 'w', encoding='utf-8') as file:
                            file.write(xml)
                        
                        await message.save_txt_file(f"{path}.txt")



    async def _file_exists(self, path) -> bool:
        return os.path.exists(path)

    async def _should_cache(self, udn):
        device: Device = await Device.query().filter(
            Device.udn == udn
        ).first()

        if not device:
            return True
        
        try:
            cache_control = device.cache_control
            last_seen = device.last_seen

            if isinstance(last_seen, str):
                last_seen = datetime.fromisoformat(last_seen)
            elapsed = datetime.now() - last_seen
            if elapsed.total_seconds() > cache_control:
                return True
            else:
                return False
        except Exception as e:
            print(f"Error checking cache for {udn}: {e}")
            return True
        



    def _normalize_upnp_url(self, location, scpdurl):
        if not scpdurl:
            return None
        return urljoin(location, scpdurl)

    async def _get_icon_data(self, url, retries=0):
        max_retries = 3
        try:
            response = await self.session.get(url)
            return await response.read()
        except (asyncio.TimeoutError, aiohttp.ClientError) as e:
            if retries < max_retries:
                wait_time = 2 ** retries  # 1s, 2s, 4s
                print(f"  -> Retry {retries + 1}/{max_retries} in {wait_time}s for {url}")
                await asyncio.sleep(wait_time)
                return await self._get_icon_data(url, retries + 1)
            else:
                print(f"  -> Failed after {max_retries} retries: {e}")
                return None
      
    async def _get_uuid_from_udn(self, udn) -> Optional[str]:
        if not udn:
            return ""
        parts = udn.split(":")
        if parts and len(parts) > 1:
            return parts[1]
        return None

    async def _get_xml_from_url(self, url, retries=0):
        if retries == 0:
            host = urlparse(url).hostname
            port = urlparse(url).port
            if not await PocketPing.is_network_available(host, port):
                return ""

        max_retries = 3
        try:
            async with self.session.get(url) as response:
                response = await self.session.get(url)
                xml = await response.text()
                self.url_calls += 1
                return xml
        except (asyncio.TimeoutError, aiohttp.ClientError) as e:
            if retries < max_retries:
                wait_time = 30 ** retries  # 1s, 2s, 4s
                print(f"  -> Retry {retries + 1}/{max_retries} in {wait_time}s for {url}")
                await asyncio.sleep(wait_time)
                return await self._get_xml_from_url(url, retries + 1)

    def _is_valid_xml(self, xml):
        try:
            ET.fromstring(xml)
            return True
        except ET.ParseError:
            return False

    def _sanitize_filename(self, name: str):
        name = name.replace(".", "-").replace("-", "_")
        return sanitize_filename(name)

    async def _get_file_path(self, uuid, filename, file_type: FILE_TYPES, sub_folders: list[str] = None) -> str:
        path = os.path.join(self.cache_dir, uuid)

        if sub_folders:
            for sub_folder in sub_folders:
                path = os.path.join(path, sub_folder.replace(".", "-").replace("-", "_"))

        # If file_type is enum, use .value
        ext = file_type.value if hasattr(file_type, "value") else file_type

        return os.path.join(path, f"{self._sanitize_filename(filename)}.{ext}")


    async def _get_description(self, uuid, udn, server, cache_control, location):
        xml = await self._get_xml_from_url(location)

        if not self._is_valid_xml(xml):
            return None, None

        meta = dd.Meta()
        meta.ip_address = urllib.parse.urlparse(location).hostname
        meta.port = urllib.parse.urlparse(location).port
        meta.location = location
        meta.server = server
        meta.cache_control = cache_control
        meta.uuid = await self._get_uuid_from_udn(udn)
        meta.last_seen = datetime.now(timezone.utc).isoformat()

        return xml, meta

        device_description = dd.DeviceDescription.from_xml(xml)

        db_device = await self.context.devices.get_device_from_udn(device_description.device.udn)

        if not db_device:
            pass

        device_description.device.udn = udn

        device_description.device.ip_address = urllib.parse.urlparse(location).hostname

        meta = dd.Meta()
        meta.ip_address = urllib.parse.urlparse(location).hostname
        meta.port = urllib.parse.urlparse(location).port
        meta.location = location
        meta.server = server
        meta.cache_control = cache_control
        meta.uuid = await self._get_uuid_from_udn(udn)
        meta.last_seen = datetime.now(timezone.utc).isoformat()

        return meta, device_description, xml
    
    async def _load_grouped_devices(self):
        devices: list[Device] = await Device.query().all()
        for device in devices:
            key = f"{device.ip_address}_{device.friendly_name}"
            self.grouped_devices[key] = device
            await device.update()

    async def _check_for_interfaces(self, device: Device):
        manager = await self.device_registry.get(device.uuid)
        interfaces = manager.interfaces
        for interface in interfaces:
            device.interfaces.append(interface)
        


            
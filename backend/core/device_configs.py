from backend.dto.device_config import Interface, Deviceconfig
from backend.dto.device_description import Meta, Device

import backend.data.entities as db

import aiofiles
import os

async def match_config(config: Deviceconfig, device: db.Device) -> Deviceconfig | None:
    match = config.match
    
    if not match:
        return None
    
    has_criteria = bool(
        match.manufacturers 
        or match.service_ids
        or match.service_types 
        or match.device_types 
        or match.model_numbers)
    if not has_criteria:
        return None
    
    if match.manufacturers:
        if not set(match.manufacturers).intersection([device.manufacturer]):
            return None

    services = device.services if isinstance(device.services, list) else await device.services.all()
    if match.service_ids:
        service_ids = [s.service_id for s in services]
        if not set(match.service_ids).intersection(service_ids):
            return None

    if match.service_types:
        service_types = [s.service_type for s in services]
        if not set(match.service_types).intersection(service_types):
            return None
    
    if match.device_types:
        if not set(match.device_types).intersection([device.device_type]):
            return None
    
    if match.model_numbers:
        if not set(match.model_numbers).intersection([device.model_number]):
            return None
    
    return config


def replace_variables(meta: Meta | dict, config: Interface | dict) -> Interface:
    meta_dict = meta.to_dict() if isinstance(meta, Meta) else meta
    config_dict = config.to_dict() if isinstance(config, Interface) else config

    def _replace(value):
        # String replacement
        if isinstance(value, str):
            for source, source_value in meta_dict.items():
                if source_value is not None:
                    value = value.replace(f"{{{source}}}", str(source_value))
            return value

        # Dict: recurse
        if isinstance(value, dict):
            return {k: _replace(v) for k, v in value.items()}

        # List: recurse (THIS was missing)
        if isinstance(value, list):
            return [_replace(v) for v in value]

        # Everything else: leave untouched
        return value

    replaced = _replace(config_dict)
    return Interface.from_dict(replaced)



async def get_meta(device: Device, cache_dir: str) -> Meta:
    path = os.path.join(cache_dir, device.uuid, "meta.json")
    async with aiofiles.open(path, 'r', encoding='utf-8') as file:
        meta_data = await file.read()
        return Meta.from_json(meta_data)
    
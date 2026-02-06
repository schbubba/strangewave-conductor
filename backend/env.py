import os
from types import MappingProxyType

from backend.core.system_info import SystemInfo

class EnvDict(dict):
    def __missing__(self, key):
        return f"{{{key}}}"

def load_env(path=".env", max_passes=5, override=True) -> dict:
    """
    Load environment variables from a .env file.
    
    Args:
        path: Path to the .env file
        max_passes: Maximum iterations for resolving variable interpolation
        override: If True, override existing environment variables. If False, keep existing ones.
    
    Returns:
        Dictionary of loaded environment variables (also sets them in os.environ)
    """
    env = {}

    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue

            k, v = line.split("=", 1)
            env[k.strip()] = v.strip()

    resolved = _resolve_env(env, max_passes)
    
    # Set environment variables (matching python-dotenv behavior)
    for k, v in resolved.items():
        if override or k not in os.environ:
            os.environ[k] = v
    
    result = EnvDict({k: _coerce_value(v) for k, v in resolved.items()})

    for k, v in result.items():
        setattr(result, k, v)
    # Return dict with coerced values for convenience
    return result


def _resolve_env(env: dict, max_passes: int) -> dict:
    sys_info = SystemInfo()
    result = env.copy()

    for _ in range(max_passes):
        try:
            changed = False
            for k, v in result.items():
                new_v = v.format_map(EnvDict(result))
                new_v = new_v.format(ip_address=sys_info.ip_address)
                if new_v != v:
                    result[k] = new_v
                    changed = True
            if not changed:
                break
        except KeyError:
            print(f"Invalid reference in .env variables. Please check for missing variables or circular references.")
            break

    return result

def _coerce_value(value: str):
    """Convert string values to appropriate Python types."""
    v = value.strip().lower()

    if v in ("true", "yes", "1", "on"):
        return True
    if v in ("false", "no", "0", "off"):
        return False

    # int
    if v.isdigit():
        return int(v)

    # float
    try:
        return float(v)
    except ValueError:
        pass

    return value
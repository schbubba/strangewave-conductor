# ./core/pring_debug.py

from backend.env import load_env
__env = load_env()

def print_debug(sender, text):
    if __env.get("DEBUG_MODE", False):
        print(f"[{sender.__class__.__name__}]: {text}")
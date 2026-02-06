import asyncio
from backend.api.api_context import ApiContext
from backend.api.api import Api
import subprocess
import sys

import os
import subprocess
import sys


def run_ngrok(port):
    command = f"ngrok http {port}"
    if os.name == 'nt': # For Windows
        subprocess.Popen(f'start "" cmd /K {command}', shell=True)
        # subprocess.run(["ngrok", "http", f"{port}"])
    elif sys.platform == 'darwin': # For macOS
        # Use osascript to tell the Terminal application to run the command in a new window
        subprocess.Popen(['osascript', '-e', f'tell app "Terminal" to do script "{command}"'])
    else: # For Linux/Unix
        # Common terminal emulators are gnome-terminal, xterm, etc.
        # This example uses gnome-terminal, adjust for other emulators if necessary (e.g., xterm -e)
        subprocess.Popen(['gnome-terminal', '--', 'bash', '-c', f'{command}; exec bash'])

# Example usage:
# Replace 'python your_script_name.py' with the command you want to run in the new terminal
# command_to_run = 'python -c "import time; print(\'Hello from new terminal\'); time.sleep(5); print(\'Closing in 5 seconds...\')"'
# run_in_new_terminal(command_to_run)
print("Original process continues...")


async def start_async():
    print("=" * 50)
    print("Starting Device Services")
    print("=" * 50)

    context = ApiContext()
    api = Api(context)

    try:
        await api.initialize()
        print("✓ All services running")
        print("=" * 50)
        print("\nPress Ctrl+C to stop\n")

        while True:
            await asyncio.sleep(1)

    except (KeyboardInterrupt, asyncio.CancelledError):
        print("\n\nShutting down...")

    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback; traceback.print_exc()

    finally:
        print("\nCleaning up...")
        try:
            await api.shutdown()
        except Exception as e:
            print(f"⚠️ Shutdown error: {e}")
        print("✓ Shutdown complete")


if __name__ == "__main__":
    asyncio.run(start_async())
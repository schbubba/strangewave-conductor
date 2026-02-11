import psutil
import os
import signal

def kill_process_on_port(port):
    for proc in psutil.process_iter(['pid', 'name']):
        try:
            for conns in proc.connections(kind='inet'):
                if conns.laddr.port == port:
                    print(f"Found process {proc.info['pid']} ({proc.info['name']}) on port {port}. Attempting to terminate...")
                    # Terminate the process politely first (SIGTERM)
                    proc.terminate()
                    try:
                        proc.wait(timeout=3) # Wait up to 3 seconds for it to exit
                    except psutil.TimeoutExpired:
                        print(f"Process {proc.info['pid']} did not terminate gracefully. Forcing kill (SIGKILL)...")
                        proc.kill() # Force kill if necessary
                    print(f"Process {proc.info['pid']} terminated.")
                    return True
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            pass
    print(f"No process found on port {port}.")
    return False

# Example usage:
port_to_kill = 3030
kill_process_on_port(port_to_kill)

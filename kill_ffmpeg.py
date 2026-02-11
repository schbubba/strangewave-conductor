import subprocess
import os
import signal

def find_and_kill_ffmpeg_processes():
    try:
        # Use pgrep to find PIDs of processes named 'ffmpeg'
        # -x ensures an exact match for the process name
        pgrep_command = ['pgrep', '-x', 'ffmpeg']
        pids_output = subprocess.check_output(pgrep_command, text=True)
        pids = pids_output.strip().split('\n')

        for pid_str in pids:
            if pid_str:
                pid = int(pid_str)
                print(f"Found ffmpeg process with PID: {pid}. Attempting to kill.")
                # Send SIGTERM signal (graceful termination request)
                os.kill(pid, signal.SIGTERM)
                # For an immediate, forceful kill, use signal.SIGKILL instead
                # os.kill(pid, signal.SIGKILL)

        print("FFmpeg processes termination attempts completed.")

    except subprocess.CalledProcessError:
        print("No ffmpeg processes found or pgrep command failed.")
    except Exception as e:
        print(f"An error occurred: {e}")

# Run the function to kill all running ffmpeg processes
find_and_kill_ffmpeg_processes()

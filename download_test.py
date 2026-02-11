import requests
import time
import os

URL = "http://192.168.1.63:5001/ums/media/53b93d06-1f6c-35f6-9cbf-1ee4c0b0cb6f/2188/Witches-of-East-End-S01E04-A-Few-Good-Talismen.mkv"
OUTPUT_FILE = "Witches-of-East-End-S01E04-A-Few-Good-Talismen.mkv"
CHUNK_SIZE = 1024 * 1024  # 1 MB

start_time = time.perf_counter()

with requests.get(URL, stream=True) as r:
    r.raise_for_status()
    with open(OUTPUT_FILE, "wb") as f:
        for chunk in r.iter_content(chunk_size=CHUNK_SIZE):
            if chunk:
                f.write(chunk)

end_time = time.perf_counter()

elapsed = end_time - start_time
file_size = os.path.getsize(OUTPUT_FILE)

mb = file_size / (1024 * 1024)
speed = mb / elapsed if elapsed > 0 else 0

print(f"Downloaded: {OUTPUT_FILE}")
print(f"Size: {mb:.2f} MB")
print(f"Time taken: {elapsed:.2f} seconds")
print(f"Average speed: {speed:.2f} MB/s")

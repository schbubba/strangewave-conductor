import requests
import urllib3
import time

# Disable warnings for self-signed certs (Samsung TVs use them)
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

TV_IP = "192.168.1.71"
PORT = 8002

APP_IDS = [
    # "org.tizen.browser",   # web browser
    "3201905018484"
]

BASE_URL = f"https://{TV_IP}:{PORT}/api/v2/applications"

for app_id in APP_IDS:
    url = f"{BASE_URL}/{app_id}"
    print(f"\nTesting app_id: {app_id}")
    try:
        response = requests.put(url, verify=False, timeout=3)
        print("Status:", response.status_code)
        if response.text:
            print("Response:", response.text)

        time.sleep(30)
    except Exception as e:
        print("Error:", e)

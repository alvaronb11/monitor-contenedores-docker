import os
import time
import json
import socket
import urllib.request
from datetime import datetime

INTERVAL = int(os.getenv("INTERVAL", "30"))
TARGET_URL = os.getenv("TARGET_URL", "http://web")
LOG_FILE = "/app/data/monitor.log"
STATUS_FILE = "/app/data/status.json"


def check_web():
    try:
        start = time.time()

        response = urllib.request.urlopen(
            TARGET_URL,
            timeout=5
        )

        elapsed = round((time.time() - start) * 1000, 2)

        return {
            "status": "OK",
            "http_code": response.status,
            "response_time_ms": elapsed
        }

    except Exception as e:
        return {
            "status": "ERROR",
            "error": str(e)
        }


def check():
    web = check_web()

    result = {
        "hostname": socket.gethostname(),
        "timestamp": datetime.now().isoformat(),
        "target": TARGET_URL,
        "web": web
    }

    print(json.dumps(result), flush=True)

    with open(STATUS_FILE, "w") as f:
        json.dump(result, f, indent=4)

    with open(LOG_FILE, "a") as f:
        f.write(json.dumps(result) + "\n")


while True:
    check()
    time.sleep(INTERVAL)
